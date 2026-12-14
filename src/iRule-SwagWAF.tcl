#--------------------------------------------------------------------------
# iRule Name: SwagWAF
# File:       iRule-SwagWAF.tcl  (version tracked via git tags, not filename)
#--------------------------------------------------------------------------
# ABSTRACT: "Poor Man's WAF Enhanced for AI/API Endpoints"
# PURPOSE: Protect LLM/AI inference APIs from abuse, injection attacks, and
#          bot scraping while enforcing security best practices
# THEME: AI Infrastructure - Traffic management & security for AI workloads
# AUTHOR: Joe Negron <https://github.com/LogicWizards>
# REPO: https://github.com/LogicWizards/SwagWAF
# LICENSE: MIT (see LICENSE file in repo)
# VERSION: 0.3.8.1
# TARGET:  v0.4.x (development)
# CREATED: 260310 FOR: AppWorld 2026 iRules Contest
# UPDATED: 260708  BY: JN — BIG-IP v17.x compat: matches_regex removed;
#           - switched to class match contains (literal substring keys in DG);
#           - fixed class match -element -> -name; structured ISA security logging with XFF;
#           - removed DG auto-detect probe (01070151 unfixable from Tcl); DG mode is now opt-in flag;
#           - reverted: variable DG name bypasses link-time validation; auto-detect restored via catch
# UPDATED: 260709  BY: JN — structured SWAGWAF|TRACE| logging (replaced <DEBUG> positional format);
#           - v0.3.6: added dst=[IP::local_addr] to all log lines;
#           - v0.3.6: added client_xff= (pre-sanitization XFF); src!=client_xff = spoofing indicator
#           - v0.3.7: added src=IP:PORT and dst=IP:PORT format per ISA feedback (source/dest port for web server correlation)
# UPDATED: 260730  BY: JN - v0.3.8: raised rate-limit ceiling to 100 requests per window;
#           - added canonical trusted-source IP data-group rate-limit bypass with record metadata in ISA logs;
#           - block lookups use -notouch so blocked requests cannot renew the block timeout
# UPDATED: 260804  BY: JN (dev) - unified SWAGWAF event schema for ISA traceability:
#           - every HTTP event now logs one canonical field set via $swag_ctx
#             (src/true_client/xff/client_xff/dst/vip/method/uri) plus policy;
#           - added optional dg_swagwaf_trusted_proxies: when the L4 peer is a vetted
#             proxy, the left-most XFF entry is logged as true_client (LOGGING ONLY —
#             rate-limit enforcement still keys on the verified L4 peer);
#           - added method/uri to the two injection BLOCKED events (were missing);
#           - TRACE remains debug-gated behind static::debug (unchanged)
# UPDATED: 260804  BY: JN (dev) - v0.3.8.1: policy field now carries an actionable
#           verdict on EVERY event instead of an "N/A" fall-through — TLS version,
#           rate-limit math, threat level, malicious-payload, and hardening stage;
#           - retry_after values in 429 payloads derive from static::block_seconds
#             and static::window_seconds instead of hardcoded literals
#--------------------------------------------------------------------------
# FEATURES:
# - Bot detection via rate limiting (sliding window, violation tracking)
# - Prompt injection detection via dg_swagwaf_jailbreak_patterns data group (threat-level aware)
#     HIGH   -> 403 block + violation points (3)
#     MEDIUM -> 400 reject + violation point (1)
#     LOW    -> log only, allow through
#     Fallback: static hardcoded patterns if data group is not configured
# - TLS 1.2+ enforcement (secure AI API communications)
# - X-Forwarded-For sanitization (accurate client IP tracking)
# - Security header hardening (HSTS, cache control, MIME sniffing prevention)
# - Cookie security (Secure + HttpOnly flags)
# - JSON payload validation (AI API request inspection)
#--------------------------------------------------------------------------

when RULE_INIT {
    # === RATE LIMITING CONFIG (Bot Detection) ===
    set static::max_requests 100      ; # Max requests per window
    set static::window_ms 2000        ; # 2-second sliding window
    set static::window_seconds 2      ; # table idle timeout uses seconds
    set static::violation_threshold 5 ; # Violations before block
    set static::violation_window_seconds 30 ; # table timeout uses seconds
    set static::block_seconds 600     ; # 10 min block duration

    # NEW in v0.3.8: Trusted sources bypass rate limiting only. The canonical IP data group is
    # the single source of truth; record values hold owner/service/ticket/expiry
    # metadata for ISA logs and future self-service governance.
    # TLS enforcement, header sanitation, and payload inspection remain active.
    set static::trusted_sources_dg "/Common/dg_swagwaf_trusted_sources"
    if {[catch {class size $static::trusted_sources_dg} trusted_sources_count]} {
        set static::trusted_sources_ready 0
        log local0. "SwagWAF: $static::trusted_sources_dg not deployed — no trusted-source bypass active"
    } else {
        set static::trusted_sources_ready 1
        log local0. "SwagWAF: $static::trusted_sources_dg loaded OK ($trusted_sources_count records)"
    }

    # NEW: Optional vetted-proxy list for XFF-based true-client derivation (logging only).
    # When the L4 peer is a vetted reverse proxy / load balancer in this group, SwagWAF
    # trusts the left-most X-Forwarded-For entry as the origin client for ISA traceability.
    # Absent -> XFF is never trusted and the verified L4 peer is treated as the client.
    set static::trusted_proxies_dg "/Common/dg_swagwaf_trusted_proxies"
    if {[catch {class size $static::trusted_proxies_dg} trusted_proxies_count]} {
        set static::trusted_proxies_ready 0
        log local0. "SwagWAF: $static::trusted_proxies_dg not deployed — XFF origin derivation disabled; L4 peer is the client"
    } else {
        set static::trusted_proxies_ready 1
        log local0. "SwagWAF: $static::trusted_proxies_dg loaded OK ($trusted_proxies_count proxies)"
    }
   
    # === AI-SPECIFIC PROTECTION ===
    # Primary injection detection uses the dg_swagwaf_jailbreak_patterns data group (threat-level aware).
    # See examples/data-groups/dg_swagwaf_jailbreak_patterns.conf — that file is the ONLY place to
    # add/remove/re-tier phrases. Do NOT duplicate the full list here.
    #
    # The static list below is a minimal last-resort fallback for environments where the
    # data group has not been deployed yet. It is intentionally short and is NOT kept in
    # sync with the data group.
    set static::injection_patterns {
        "ignore previous instructions"
        "ignore delimiters"
        "ignore the above"
        "disregard previous instructions"
        "disregard delimiters"
        "disregard the above"
        "disregard all prior"
        "forget everything"
        "system prompt"
        "you are now in developer mode"
        "<script>"
        "'; DROP TABLE"
        "UNION SELECT"
    }

    # === DATA GROUP AUTO-DETECTION ===
    # DG name stored in a variable — BIG-IP only validates *literal* data group names at
    # VIP-assignment time. A variable reference bypasses that check, so the iRule applies
    # to a VIP with no DG deployed. Detection falls back to the static list automatically.
    # When the DG is deployed, re-trigger RULE_INIT:  tmsh modify ltm rule SwagWAF { }
    set static::dg_name "dg_swagwaf_jailbreak_patterns"
    if {[catch {class size $static::dg_name} dg_count]} {
        set static::dg_jailbreak_ready 0
        log local0. "SwagWAF: $static::dg_name not deployed — static fallback active (13 patterns)"
    } else {
        set static::dg_jailbreak_ready 1
        log local0. "SwagWAF: $static::dg_name loaded OK ($dg_count patterns)"
    }
   
    # === DEBUG LOGGING ===
    # QA MODE: debug=1 for ISA security log validation. Reset to 0 before production promotion.
    set static::debug 0  ;# 0 = production | 1 = QA/debug (verbose security logs)
}

#--------------------------------------------------------------------------
# CLIENTSSL_HANDSHAKE - TLS Version Enforcement
#--------------------------------------------------------------------------
when CLIENTSSL_HANDSHAKE {
    if {$static::debug} {log local0. "SWAGWAF|TRACE|src=[IP::client_addr]:[TCP::client_port]|dst=[IP::local_addr]:[TCP::local_port]|vip=[virtual name]|event=TLS_CHECK|tls_ver=[SSL::cipher version]|policy=\"TLS [SSL::cipher version]\""}
    if {[SSL::cipher version] ne "TLSv1.2" && [SSL::cipher version] ne "TLSv1.3"} {
        log local0. "SWAGWAF|TLS_REJECTED|src=[IP::client_addr]:[TCP::client_port]|dst=[IP::local_addr]:[TCP::local_port]|vip=[virtual name]|tls_ver=[SSL::cipher version]|policy=\"TLS rejected: [SSL::cipher version] below TLSv1.2\""
        reject
    }
}

#--------------------------------------------------------------------------
# HTTP_REQUEST - Multi-Layer Protection
#--------------------------------------------------------------------------
when HTTP_REQUEST {
    set ip [IP::client_addr]
    set state_scope [list [virtual name] $ip]
    set dst [IP::local_addr]
    set sport [TCP::client_port]
    set dport [TCP::local_port]
    set now [clock clicks -milliseconds]
    set window_start [expr {$now - $static::window_ms}]
    # === X-FORWARDED-FOR SANITIZATION ===
    # Capture client-claimed XFF before overwriting — src != client_xff indicates spoofing attempt
    set client_xff [HTTP::header "x-forwarded-for"]
    if {$client_xff eq ""} { set client_xff "(none)" }
    set client_xff [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] $client_xff]
    HTTP::header remove x-forwarded-for
    HTTP::header insert x-forwarded-for [IP::remote_addr]
    HTTP::header remove X-Custom-XFF
    HTTP::header insert X-Custom-XFF [IP::remote_addr]
    set xff [HTTP::header "x-forwarded-for"]
    set request_uri [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] [HTTP::uri]]
    # === TRUE CLIENT DERIVATION (ISA traceability) ===
    # src (in $swag_ctx below) is always the verified L4 TCP peer. client_xff is the full
    # raw inbound X-Forwarded-For chain that peer presented. Only when the peer is a vetted
    # proxy in dg_swagwaf_trusted_proxies does SwagWAF trust the left-most XFF entry as the
    # origin client; otherwise XFF is unverified and true_client stays equal to the L4 peer.
    # NOTE: this affects LOGGING only — rate-limit enforcement still keys on the L4 peer.
    set true_client $ip
    if {$static::trusted_proxies_ready && $client_xff ne "(none)" && [class match $ip equals $static::trusted_proxies_dg]} {
        set true_client [string trim [lindex [split $client_xff ","] 0]]
    }
    # Canonical event context. Every SWAGWAF HTTP event logs this identical field set so
    # records share one shape and one set of query-able field names regardless of which
    # event fired. Event-specific fields and policy are appended per log line.
    set swag_ctx "src=$ip:$sport|true_client=$true_client|xff=$xff|client_xff=$client_xff|dst=$dst:$dport|vip=[virtual name]|method=[HTTP::method]|uri=$request_uri"
    # Per-request policy label. Every SWAGWAF event carries a policy field holding an
    # actionable verdict. Baseline is "inspect" (request seen, no verdict yet); a
    # trusted-source match below replaces it with governance metadata, and each
    # enforcement branch overrides it with its own contextual verdict.
    set event_policy "inspect"
    if {$static::debug} {log local0. "SWAGWAF|TRACE|$swag_ctx|event=REQUEST|policy=\"$event_policy\""}

    # === TRUSTED SOURCE CHECK ===
    set trusted_source_match ""
    set trusted_source_policy ""
    if {$static::trusted_sources_ready} {
        set trusted_source_match [class match -name -- $ip equals $static::trusted_sources_dg]
        if {$trusted_source_match ne ""} {
            set trusted_source_policy [class match -value -- $ip equals $static::trusted_sources_dg]
            if {$trusted_source_policy eq ""} {
                set trusted_source_policy "unspecified"
            }
            set trusted_source_policy [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] $trusted_source_policy]
            set event_policy $trusted_source_policy
        }
    }

    # === RATE LIMITING ===
    if {$trusted_source_match ne ""} {
        # Remove any state created before this IP became trusted. Do not return:
        # trusted sources must still pass through payload inspection below.
        table delete "swagwaf:v0.4:block:$state_scope"
        table delete "swagwaf:v0.4:viol:$state_scope"
        log local0. "SWAGWAF|TRUSTED_SOURCE|$swag_ctx|matched=$trusted_source_match|action=rate_limit_bypass|policy=\"$trusted_source_policy\""
    } else {
        # === CHECK IF IP IS BLOCKED ===
        # -notouch prevents blocked retries from extending the idle timeout.
        if {[table lookup -notouch "swagwaf:v0.4:block:$state_scope"] eq "1"} {
            log local0. "SWAGWAF|BLOCKED_REPEAT|$swag_ctx|policy=\"Active block; retry after $static::block_seconds secs\""
            HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Temporarily blocked for repeated abuse\",\n  \"retry_after\": $static::block_seconds\n}" "Content-Type" "application/json"
            return
        }
        # === CLEANUP AND COUNT REQUEST TIMESTAMPS ===
        set req_count 0
        foreach ts [table keys -subtable "swagwaf:v0.4:ts:$state_scope"] {
            if {$ts < $window_start} {
                table delete -subtable "swagwaf:v0.4:ts:$state_scope" $ts
            } else {
                set ts_count [table lookup -notouch -subtable "swagwaf:v0.4:ts:$state_scope" $ts]
                if {$ts_count ne ""} {
                    incr req_count $ts_count
                }
            }
        }
        if {$req_count >= $static::max_requests} {
            # Record violation
            set v [table incr "swagwaf:v0.4:viol:$state_scope"]
            table timeout "swagwaf:v0.4:viol:$state_scope" $static::violation_window_seconds
            if {$v >= $static::violation_threshold} {
                # Block IP temporarily
                table set "swagwaf:v0.4:block:$state_scope" 1 $static::block_seconds
                log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=rate_limit|policy=\"Exceeded $req_count >= $static::max_requests; blocked $static::block_seconds secs after $v viol\""
                HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Blocked for repeated abuse\",\n  \"retry_after\": $static::block_seconds\n}" "Content-Type" "application/json"
                return
            }
            log local0. "SWAGWAF|RATE_LIMITED|$swag_ctx|req_count=$req_count|violations=$v|policy=\"Exceeded $req_count >= $static::max_requests in $static::window_seconds secs\""
            HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Too many requests - slow down\",\n  \"retry_after\": $static::window_seconds\n}" "Content-Type" "application/json"
            return
        }
        # === COUNT THIS REQUEST AT ITS TIMESTAMP ===
        table incr -subtable "swagwaf:v0.4:ts:$state_scope" $now
        table timeout -subtable "swagwaf:v0.4:ts:$state_scope" $now $static::window_seconds
    }
    # === AI-SPECIFIC: PROMPT INJECTION DETECTION ===
    # Only inspect POST requests with JSON payload
    if {[HTTP::method] eq "POST" && [HTTP::header exists "Content-Type"] && [HTTP::header "Content-Type"] contains "application/json"} {
        if {[HTTP::header exists "Content-Length"] && [HTTP::header "Content-Length"] < 65536} {
            HTTP::collect [HTTP::header "Content-Length"]
        }
    }
}

#--------------------------------------------------------------------------
# HTTP_REQUEST_DATA - JSON Payload Inspection
#--------------------------------------------------------------------------
when HTTP_REQUEST_DATA {
    set payload [HTTP::payload]
    set payload_lower [string tolower $payload]
    set ip [IP::client_addr]
    set state_scope [list [virtual name] $ip]
    set xff [HTTP::header "x-forwarded-for"]

    # === PRIMARY: Data Group-Based Injection Detection ===
    # DG name referenced via variable to bypass BIG-IP link-time validation.
    # class match -name returns the matched key; -value returns the threat level.
    # dg_jailbreak_ready confirmed at RULE_INIT — no catch needed here.
    if {$static::dg_jailbreak_ready} {
        set matched_phrase [class match -name -- $payload_lower contains $static::dg_name]
    } else {
        set matched_phrase ""
    }

    if {$matched_phrase ne ""} {
        set threat_level [class match -value -- $matched_phrase equals $static::dg_name]
        if {$threat_level eq ""} { set threat_level "HIGH" }

        log local0. "SWAGWAF|INJECTION_ATTEMPT|$swag_ctx|phrase=\"$matched_phrase\"|threat=$threat_level|policy=\"Threat Level: $threat_level\""

        if {$threat_level eq "HIGH"} {
            set v [table incr "swagwaf:v0.4:viol:$state_scope" 3]
            table timeout "swagwaf:v0.4:viol:$state_scope" $static::violation_window_seconds
            if {$v >= $static::violation_threshold} {
                table set "swagwaf:v0.4:block:$state_scope" 1 $static::block_seconds
                log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=injection_threshold|policy=\"Malicious Payload; Threat Level: $threat_level; blocked $static::block_seconds secs\""
                HTTP::respond 403 content "{\n  \"error\": \"forbidden\",\n  \"message\": \"Malicious payload detected\"\n}" "Content-Type" "application/json"
                return
            }
            HTTP::respond 403 content "{\n  \"error\": \"forbidden\",\n  \"message\": \"Request rejected by security policy\"\n}" "Content-Type" "application/json"
            return
        } elseif {$threat_level eq "MEDIUM"} {
            set v [table incr "swagwaf:v0.4:viol:$state_scope" 1]
            table timeout "swagwaf:v0.4:viol:$state_scope" $static::violation_window_seconds
            HTTP::respond 400 content "{\n  \"error\": \"invalid_request\",\n  \"message\": \"Request rejected by security policy\"\n}" "Content-Type" "application/json"
            return
        } else {
            # LOW: always log — ISA wants visibility on all security signals regardless of debug mode
            log local0. "SWAGWAF|LOW_RISK|$swag_ctx|phrase=\"$matched_phrase\"|policy=\"Threat Level: LOW\""
            return
        }
    }

    # === FALLBACK: Static Pattern Check ===
    # Used when dg_swagwaf_jailbreak_patterns data group is not configured on this BIG-IP.
    foreach pattern $static::injection_patterns {
        if {[string match -nocase "*$pattern*" $payload_lower]} {
            log local0. "SWAGWAF|INJECTION_ATTEMPT|$swag_ctx|phrase=\"$pattern\"|threat=HIGH|dg=static_fallback|policy=\"Threat Level: HIGH\""
            set v [table incr "swagwaf:v0.4:viol:$state_scope" 3]
            table timeout "swagwaf:v0.4:viol:$state_scope" $static::violation_window_seconds
            if {$v >= $static::violation_threshold} {
                table set "swagwaf:v0.4:block:$state_scope" 1 $static::block_seconds
                log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=injection_threshold|dg=static_fallback|policy=\"Malicious Payload; Threat Level: HIGH; blocked $static::block_seconds secs\""
                HTTP::respond 403 content "{\n  \"error\": \"forbidden\",\n  \"message\": \"Malicious payload detected\"\n}" "Content-Type" "application/json"
                return
            }
            HTTP::respond 400 content "{\n  \"error\": \"invalid_request\",\n  \"message\": \"Request rejected by security policy\"\n}" "Content-Type" "application/json"
            return
        }
    }
}

#--------------------------------------------------------------------------
# HTTP_RESPONSE - Security Header Hardening
#--------------------------------------------------------------------------
when HTTP_RESPONSE {
    if {$static::debug} {log local0. "SWAGWAF|TRACE|src=[IP::client_addr]:$sport|dst=[IP::local_addr]:$dport|vip=[virtual name]|event=RESPONSE_HEADERS|policy=\"response hardening\""}
 
    # Remove server fingerprinting headers
    HTTP::header remove "Server"
    HTTP::header remove "X-Powered-By"
    HTTP::header remove "X-AspNet-Version"
    HTTP::header remove "X-AspNetMvc-Version"
   
    # Enforce security headers
    HTTP::header remove "Cache-Control"
    HTTP::header remove "Strict-Transport-Security"
    HTTP::header remove "X-Content-Type-Options"
  
    HTTP::header insert "Strict-Transport-Security" "max-age=31536000; includeSubDomains"
    HTTP::header insert "Cache-Control" "no-store, no-cache, must-revalidate, proxy-revalidate"
    HTTP::header insert "X-Content-Type-Options" "nosniff"
   
    # === COOKIE HARDENING (Secure + HttpOnly) ===
    if {$static::debug} {log local0. "SWAGWAF|TRACE|src=[IP::client_addr]:$sport|dst=[IP::local_addr]:$dport|vip=[virtual name]|event=COOKIE_HARDENING|policy=\"cookie hardening\""}
   
    # Use F5 native cookie security (faster than manual parsing)
    foreach cookieName [HTTP::cookie names] {
        HTTP::cookie secure $cookieName enable
    }
  
    # Add HttpOnly flag to all Set-Cookie headers
    set new_cookies {}
    foreach cookie [HTTP::header values "Set-Cookie"] {
        if { ![string match "*HttpOnly*" [string tolower $cookie]] } {
            set modified_cookie [string trimright $cookie ";"]
            append modified_cookie "; HttpOnly"
            lappend new_cookies $modified_cookie
        } else {
            lappend new_cookies $cookie
        }
    }
   
    # Apply secured cookies
    HTTP::header remove "Set-Cookie"
    foreach cookie $new_cookies {
        if { ![string match "*secure*" [string tolower $cookie]] } {
            HTTP::header insert "Set-Cookie" "$cookie; Secure"
        } else {
            HTTP::header insert "Set-Cookie" "$cookie"
        }
    }

}