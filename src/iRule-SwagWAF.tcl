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
# COPYRIGHT: 2026 Joe Negron
# LICENSE: GPL-3.0-only (see LICENSE file in repo)
# VERSION:  0.4.1-rc.261222.2
# TARGET:  SwagWAF v0.4.1 (draft)
# CREATED: 260310 FOR: AppWorld 2026 iRules Contest
# UPDATED: 260708  BY: JN - BIG-IP v17.x compat: matches_regex removed;
#           - switched to class match contains (literal substring keys in DG);
#           - fixed class match -element -> -name; structured ISA security logging with XFF;
#           - removed DG auto-detect probe (01070151 unfixable from Tcl); DG mode is now opt-in flag;
#           - reverted: variable DG name bypasses link-time validation; auto-detect restored via catch
# UPDATED: 260709  BY: JN - structured SWAGWAF|TRACE| logging (replaced <DEBUG> positional format);
#           - v0.3.6: added dst=[IP::local_addr] to all log lines;
#           - v0.3.6: added client_xff= (pre-sanitization XFF); src!=client_xff = spoofing indicator
#           - v0.3.7: added src=IP:PORT and dst=IP:PORT format per ISA feedback
#             (source/dest port for web server correlation)
# UPDATED: 260730  BY: JN - v0.3.8: raised rate-limit ceiling to 100 requests per window;
#           - added canonical trusted-source IP data-group rate-limit bypass with record metadata in ISA logs;
#           - block lookups use -notouch so blocked requests cannot renew the block timeout
# UPDATED: 260804  BY: JN (dev) - unified SWAGWAF event schema for ISA traceability:
#           - every HTTP event now logs one canonical field set via $swag_ctx
#             (src/true_client/xff/client_xff/dst/vip/method/uri) plus policy;
#           - added optional dg_swagwaf_trusted_proxies: when the L4 peer is a vetted
#             proxy, the left-most XFF entry is logged as true_client (LOGGING ONLY -
#             rate-limit enforcement still keys on the verified L4 peer);
#           - added method/uri to the two injection BLOCKED events (were missing);
#           - TRACE remains debug-gated behind static::debug (unchanged)
# UPDATED: 260804  BY: JN (dev) - v0.3.8.1: policy field now carries an actionable
#           verdict on EVERY event instead of an "N/A" fall-through - TLS version,
#           rate-limit math, threat level, malicious-payload, and hardening stage;
#           - 429 retry_after fields and headers use the remaining wait
#             and static::window_seconds instead of hardcoded literals
# UPDATED: 261214 BY: Joe Negron - LogicWizards - align logged and forwarded
#           client address; forwarded claims remain unverified
# UPDATED: 261215 BY: Joe Negron - LogicWizards - align checkpoint version
# UPDATED: 261216 BY: Joe Negron - LogicWizards
# UPDATED: 261217 BY: Joe Negron - LogicWizards - Tcl compatibility
<<<<<<< HEAD
# UPDATED: 261218 BY: Joe Negron - LogicWizards - cross-VIP block warning
# UPDATED: 261219 BY: Copilot-SDK.VSCode - LogicWizards - QA build checkpoint
# UPDATED: 261221 BY: Joe Negron - LogicWizards - opt-in canary build marker
# UPDATED: 261222 BY: Joe Negron - LogicWizards - candidate identity
# UPDATED: 261222 BY: Joe Negron - LogicWizards - bounded block discovery
=======
# UPDATED: 261223 BY: Joe Negron - LogicWizards - fixed timer review candidate
>>>>>>> origin/design/261218-age-gist-bridge
#--------------------------------------------------------------------------
# FEATURES:
# - Bot detection via rate limiting (sliding window, violation tracking)
# - Prompt injection detection via dg_swagwaf_jailbreak_patterns data group (threat-level aware)
#     HIGH   -> 403 block + violation points (3)
#     MEDIUM -> 400 reject + violation point (1)
#     LOW    -> log only, allow through
#     Fallback: static hardcoded patterns if data group is not configured
# - TLS 1.2+ enforcement (secure AI API communications)
# - X-Forwarded-For normalization and client-address provenance
# - Security header hardening (HSTS, cache control, MIME sniffing prevention)
# - Cookie security (Secure + HttpOnly flags)
# - JSON payload validation (AI API request inspection)
#--------------------------------------------------------------------------

proc swagwaf_warn_multi_vip_block {state_client vip context preference new_block} {
    set block_key "swagwaf:v0.4:block:[list $vip $state_client]"
    if {[table lookup -notouch $block_key] ne "1"} {
        return
    }
    set remaining [table timeout -remaining $block_key]
    if {$remaining eq "" || $remaining <= 0} {
        return
    }

    set index "swagwaf:v0.4:blocked-vips:$state_client"
    table set -subtable $index $vip 1 $remaining $remaining
    set other_vips [table keys -subtable $index -notouch]
    set scan_key "swagwaf:v0.4:discovery-scan:[list $vip $state_client]"
    set scan_count [table incr -notouch $scan_key]
    if {$scan_count == 1} {
        table timeout $scan_key 5
        table lifetime $scan_key 5
    }
    if {$new_block || $scan_count == 1} {
        set group "/Common/dg_swagwaf_block_participants"
        set participants {}
        set reason ""
        set search_started 0
        if {[catch {
            if {![class exists $group]} {
                set reason "missing"
            } elseif {[class type $group] ne "string"} {
                set reason "wrong_type"
            } else {
                set count [class size $group]
                if {$count == 0} {
                    set reason "empty"
                } elseif {$count > 32} {
                    set reason "oversized"
                } else {
                    set search_id [class startsearch $group]
                    set search_started 1
                    while {[class anymore $group $search_id]} {
                        if {[llength $participants] >= 32} {
                            set reason "oversized"
                            break
                        }
                        set participant [class nextelement -name -- $group $search_id]
                        if {![regexp {^(/[A-Za-z0-9_.-]+){2,}$} $participant] ||
                            [lsearch -exact $participants $participant] >= 0} {
                            set reason "malformed"
                            break
                        }
                        lappend participants $participant
                    }
                    if {$reason eq "" &&
                        ([llength $participants] != $count || [class size $group] != $count)} {
                        set reason "changed"
                    }
                }
            }
        }]} {
            set reason "unreadable"
        }
        if {$search_started && [catch {class donesearch $group $search_id}]} {
            set reason "unreadable"
        }
        if {$reason ne ""} {
            set diagnostic_key "swagwaf:v0.4:discovery-incomplete:[list $vip]"
            if {[table incr -notouch $diagnostic_key] == 1} {
                table timeout $diagnostic_key 60
                table lifetime $diagnostic_key 60
                log local0. "SWAGWAF|DISCOVERY_INCOMPLETE|$context|reason=$reason|policy=\"Participant discovery incomplete\""
            }
        } else {
            foreach participant $participants {
                if {[lsearch -exact $other_vips $participant] < 0} {
                    lappend other_vips $participant
                }
            }
        }
    }
    foreach other_vip $other_vips {
        if {$other_vip eq $vip} {
            continue
        }
        set other_key "swagwaf:v0.4:block:[list $other_vip $state_client]"
        if {[table lookup -notouch $other_key] ne "1"} {
            continue
        }
        set other_remaining [table timeout -remaining $other_key]
        if {$other_remaining eq "" || $other_remaining <= 0} {
            continue
        }
        set action "warn_only"
        if {$preference eq "LOCAL_ONLY"} {
            set action "local_block"
        } elseif {$preference eq "GLOBAL"} {
            set global_key "swagwaf:v0.4:global-block:$state_client"
            table add $global_key 1 $remaining $remaining
            set action "global_block"
        }
        set pair [lsort [list $vip $other_vip]]
        set warning_key "swagwaf:v0.4:multi-vip-warning:[list $state_client $pair $preference]"
        if {[table incr -notouch $warning_key] == 1} {
            table timeout $warning_key 60
            table lifetime $warning_key 60
            log local0. "SWAGWAF|MULTI_VIP_BLOCK_WARNING|$context|other_vip=$other_vip|preference=$preference|action=$action|policy=\"WARNING: Potential Target: $other_vip\""
        }
    }
}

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
    set static::trusted_proxies_dg "/Common/dg_swagwaf_trusted_proxies"
    if {[catch {class size $static::trusted_sources_dg} trusted_sources_count]} {
        set static::trusted_sources_ready 0
        log local0. "SwagWAF: $static::trusted_sources_dg not deployed - no trusted-source bypass active"
    } else {
        set static::trusted_sources_ready 1
        log local0. "SwagWAF: $static::trusted_sources_dg loaded OK ($trusted_sources_count records)"
    }

    # === AI-SPECIFIC PROTECTION ===
    # Primary injection detection uses the dg_swagwaf_jailbreak_patterns data group (threat-level aware).
    # See examples/data-groups/dg_swagwaf_jailbreak_patterns.conf - that file is the ONLY place to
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
    # DG name stored in a variable - BIG-IP only validates *literal* data group names at
    # VIP-assignment time. A variable reference bypasses that check, so the iRule applies
    # to a VIP with no DG deployed. Detection falls back to the static list automatically.
    # When the DG is deployed, re-trigger RULE_INIT:  tmsh modify ltm rule SwagWAF { }
    set static::dg_name "dg_swagwaf_jailbreak_patterns"
    if {[catch {class size $static::dg_name} dg_count]} {
        set static::dg_jailbreak_ready 0
        log local0. "SwagWAF: $static::dg_name not deployed - static fallback active (13 patterns)"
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
    set peer [IP::client_addr]
    set dst [IP::local_addr]
    set sport [TCP::client_port]
    set dport [TCP::local_port]
    set now [clock clicks -milliseconds]
    # === CLIENT ADDRESS FOR LOGGING AND FORWARDING ===
    set received_xff {}
    set xff_count [HTTP::header count x-forwarded-for]
    if {$xff_count == 1} {
        set received_xff [list [HTTP::header x-forwarded-for]]
    } elseif {$xff_count > 1} {
        set received_xff [HTTP::header values x-forwarded-for]
    }
    set client_xff [join $received_xff ", "]
    if {$client_xff eq ""} { set client_xff "(none)" }
    set client_xff [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] $client_xff]
    if {[string length $client_xff] > 256} {
        set client_xff "[string range $client_xff 0 243] (truncated)"
    }
    set true_client $peer
    set identity_source "peer"
    set identity_trust "transport_peer"
    set invalid_client_ip 0
    set trusted_proxy 0
    set proxy_policy_invalid [catch {class exists $static::trusted_proxies_dg} proxy_group_exists]
    if {!$proxy_policy_invalid && $proxy_group_exists} {
        if {[catch {class type $static::trusted_proxies_dg} proxy_group_type] ||
            ![string equal -nocase $proxy_group_type "ip"] ||
            [catch {class match $peer equals $static::trusted_proxies_dg} trusted_proxy]} {
            set proxy_policy_invalid 1
        }
    }
    if {$proxy_policy_invalid} {
        set proxy_diag_key "swagwaf:v0.4:invalid-proxy-policy:[virtual name]"
        if {[table incr -notouch $proxy_diag_key] == 1} {
            table timeout $proxy_diag_key 60
            log local0. "SWAGWAF|PROXY_POLICY_INVALID|vip=[virtual name]|action=reject|policy=\"Invalid trusted proxy data group\""
        }
        HTTP::respond 503 content "{\"error\":\"invalid_security_policy\"}" "Content-Type" "application/json"
        return
    }
    if {$trusted_proxy} {
        set forwarded_candidate ""
        if {[HTTP::header count x-client-ip] == 1} {
            set forwarded_candidate [string trim [HTTP::header x-client-ip]]
        }
        if {$forwarded_candidate ne "" &&
            [regexp {^[0-9a-fA-F:.]+$} $forwarded_candidate] &&
            ([string first "." $forwarded_candidate] >= 0 ||
             [string first ":" $forwarded_candidate] >= 0) &&
            ![catch {IP::addr $forwarded_candidate equals $forwarded_candidate} valid_client] &&
            $valid_client} {
            set true_client $forwarded_candidate
            set identity_source "x-client-ip"
            set identity_trust "trusted_proxy_claim"
        } else {
            set invalid_client_ip 1
        }
    }
    set ip $true_client
    set state_client $ip
    if {[string first ":" $ip] >= 0} {
        # Pack the validated IPv6 address for state only. Keep the route domain
        # distinct and leave the selected address intact for policy, logs and headers.
        set v6_host [lindex [split $ip "%"] 0]
        set v6_words [split [string trim [string map {:: :gap:} $v6_host] ":"] ":"]
        set v6_tail [lindex $v6_words end]
        if {[string first "." $v6_tail] >= 0} {
            set octets [scan $v6_tail "%d.%d.%d.%d"]
            set v6_words [lreplace $v6_words end end \
                [format "%02x%02x" [lindex $octets 0] [lindex $octets 1]] \
                [format "%02x%02x" [lindex $octets 2] [lindex $octets 3]]]
        }
        set state_client "v6:"
        foreach word $v6_words {
            if {$word eq "gap"} {
                # The gap marker occupies one list element, not a 16-bit word.
                append state_client [string repeat 0000 [expr {9 - [llength $v6_words]}]]
            } else {
                append state_client [string range "000$word" end-3 end]
            }
        }
        set state_client [string tolower $state_client]
        append state_client [string range $ip [string length $v6_host] end]
    }
    set state_scope [list [virtual name] $state_client]
    set settings_vip [virtual name]
    if {[info exists swag_settings_cache_vip] &&
        $swag_settings_cache_vip eq $settings_vip} {
        array set swag_settings_values_v041 $swag_settings_cache
    }
    if {![info exists swag_settings_cache_vip] ||
        $swag_settings_cache_vip ne $settings_vip ||
        $now < $swag_settings_cache_time ||
        $now - $swag_settings_cache_time >= $swag_settings_values_v041(settings_cache_ms)} {
        array set swag_settings_next_v041 [list \
            max_requests $static::max_requests \
            window_ms $static::window_ms \
            violation_threshold $static::violation_threshold \
            violation_window_seconds $static::violation_window_seconds \
            block_seconds $static::block_seconds \
            settings_cache_ms 1000 \
            cross_vip_action WARN_ONLY]
        set settings_invalid 0
        foreach settings_dg [list "/Common/dg_swagwaf_defaults" "${settings_vip}_DG"] {
            if {[class exists $settings_dg]} {
                if {[catch {class type $settings_dg} settings_type] ||
                    ![string equal -nocase $settings_type "string"]} {
                    set settings_invalid 1
                    break
                }
                foreach setting {max_requests window_ms violation_threshold violation_window_seconds block_seconds settings_cache_ms cross_vip_action} {
                    if {[catch {class match -name -- $setting equals $settings_dg} setting_name]} {
                        set settings_invalid 1
                        break
                    }
                    if {$setting_name eq ""} { continue }
                    if {[catch {class match -value -- $setting equals $settings_dg} setting_value]} {
                        set settings_invalid 1
                        break
                    }
                    if {$setting_value eq ""} { continue }
                    if {$setting eq "cross_vip_action"} {
                        if {[lsearch -exact {WARN_ONLY LOCAL_ONLY GLOBAL} $setting_value] < 0} {
                            set settings_invalid 1
                            break
                        }
                    } else {
                        if {![regexp {^[1-9][0-9]*$} $setting_value]} {
                            set settings_invalid 1
                            break
                        }
                    }
                    set swag_settings_next_v041($setting) $setting_value
                }
                if {$settings_invalid} { break }
            }
        }
        if {$settings_invalid} {
            set settings_diag_key "swagwaf:v0.4:invalid-settings:$settings_vip"
            if {[table incr -notouch $settings_diag_key] == 1} {
                table timeout $settings_diag_key 60
                log local0. "SWAGWAF|SETTINGS_INVALID|vip=$settings_vip|action=reject|policy=\"Invalid settings data group or value\""
            }
            HTTP::respond 503 content "{\"error\":\"invalid_security_policy\"}" "Content-Type" "application/json"
            return
        }
        set swag_settings_cache [array get swag_settings_next_v041]
        set swag_settings_cache_vip $settings_vip
        set swag_settings_cache_time $now
    }
    array set swag_settings_values_v041 $swag_settings_cache
    set max_requests $swag_settings_values_v041(max_requests)
    set window_ms $swag_settings_values_v041(window_ms)
    set window_seconds [expr {($window_ms + 999) / 1000}]
    set violation_threshold $swag_settings_values_v041(violation_threshold)
    set violation_window_seconds $swag_settings_values_v041(violation_window_seconds)
    set block_seconds $swag_settings_values_v041(block_seconds)
    set cross_vip_action $swag_settings_values_v041(cross_vip_action)
    set swag_canary_build_header 0
    set canary_dg "${settings_vip}_DG"
    set canary_invalid 0
    if {[class exists $canary_dg]} {
        if {[catch {class type $canary_dg} canary_type] ||
            ![string equal -nocase $canary_type "string"] ||
            [catch {class match -name -- canary_build_header equals $canary_dg} canary_name]} {
            set canary_invalid 1
        } elseif {$canary_name ne ""} {
            if {[catch {class match -value -- canary_build_header equals $canary_dg} canary_value] ||
                ($canary_value ne "" && [lsearch -exact {0 1} $canary_value] < 0)} {
                set canary_invalid 1
            } elseif {$canary_value ne ""} {
                set swag_canary_build_header $canary_value
            }
        }
    }
    if {$canary_invalid} {
        set settings_diag_key "swagwaf:v0.4:invalid-settings:$settings_vip"
        if {[table incr -notouch $settings_diag_key] == 1} {
            table timeout $settings_diag_key 60
            log local0. "SWAGWAF|SETTINGS_INVALID|vip=$settings_vip|action=reject|policy=\"Invalid settings data group or value\""
        }
        HTTP::respond 503 content "{\"error\":\"invalid_security_policy\"}" "Content-Type" "application/json"
        return
    }
    set window_start [expr {$now - $window_ms}]
    HTTP::header remove x-forwarded-for
    HTTP::header insert x-forwarded-for $true_client
    HTTP::header remove x-forward-for
    HTTP::header insert x-forward-for $true_client
    HTTP::header remove X-Custom-XFF
    HTTP::header insert X-Custom-XFF $true_client
    set xff [HTTP::header "x-forwarded-for"]
    set request_uri [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] [HTTP::uri]]
    if {[string length $request_uri] > 256} {
        set request_uri "[string range $request_uri 0 243] (truncated)"
    }
    # Canonical event context. Every SWAGWAF HTTP event logs this identical field set so
    # records share one shape and one set of query-able field names regardless of which
    # event fired. Event-specific fields and policy are appended per log line.
    set swag_ctx "src=$peer:$sport|true_client=$true_client|xff=$xff|client_xff=$client_xff|src_ip=$peer|src_port=$sport|identity_source=$identity_source|identity_trust=$identity_trust|dst=$dst:$dport|vip=[virtual name]|method=[HTTP::method]|uri=$request_uri"
    # Per-request policy label. Every SWAGWAF event carries a policy field holding an
    # actionable verdict. Baseline is "inspect" (request seen, no verdict yet); a
    # trusted-source match below replaces it with governance metadata, and each
    # enforcement branch overrides it with its own contextual verdict.
    set event_policy "inspect"
    if {$static::debug} {log local0. "SWAGWAF|TRACE|$swag_ctx|event=REQUEST|policy=\"$event_policy\""}
    if {$invalid_client_ip} {
        set identity_diag [table incr -notouch "swagwaf:v0.4:invalid-client:[list [virtual name] $peer]"]
        if {$identity_diag == 1} {
            table timeout "swagwaf:v0.4:invalid-client:[list [virtual name] $peer]" 60
            log local0. "SWAGWAF|INVALID_CLIENT_IP|$swag_ctx|action=peer_fallback|policy=\"Missing, duplicate or invalid proxy client address\""
        }
    }
    log local0. "SWAGWAF|CLIENT_IDENTITY|$swag_ctx|policy=\"Forwarded client address\""

    # === PER-VIP SOURCE EXCEPTION ===
    set swag_observe_mode 0
    set swag_invalid_exception 0
    if {![info exists swag_source_cache_key] ||
        $swag_source_cache_key ne $state_scope ||
        $now < $swag_source_cache_time ||
        $now - $swag_source_cache_time >= 1000} {
        set swag_source_cache_key $state_scope
        set swag_source_cache_time $now
        set swag_source_cache_mode "none"
        set swag_source_cache_expiry 0
        set swag_source_cache_context ""
        set source_dg "[virtual name]_sources_DG"
        if {[class exists $source_dg]} {
            if {![string equal -nocase [class type $source_dg] "ip"]} {
                set swag_source_cache_mode "invalid"
            } else {
                set source_record [class match -element -- $ip equals $source_dg]
                if {$source_record ne ""} {
                    set source_name [lindex $source_record 0]
                    set source_metadata [lindex $source_record 1]
                    set source_mode ""
                    set source_owner ""
                    set source_reason ""
                    set source_expires ""
                    set source_invalid 0
                    set source_seen {}
                    foreach item [split $source_metadata ";"] {
                        set separator [string first "=" $item]
                        if {$separator <= 0} {
                            set source_invalid 1
                            break
                        }
                        set field [string range $item 0 [expr {$separator - 1}]]
                        set value [string range $item [expr {$separator + 1}] end]
                        if {$field eq "mode" || $field eq "owner" ||
                            $field eq "reason" || $field eq "expires"} {
                            if {[lsearch -exact $source_seen $field] >= 0} {
                                set source_invalid 1
                                break
                            }
                            lappend source_seen $field
                            switch -- $field {
                                mode { set source_mode $value }
                                owner { set source_owner $value }
                                reason { set source_reason $value }
                                expires { set source_expires $value }
                            }
                        }
                    }
                    if {$source_mode ne "rate-observe" ||
                        [string trim $source_owner] eq "" ||
                        [string trim $source_reason] eq "" ||
                        ![regexp {^([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{2}:[0-9]{2}:[0-9]{2})(Z|\+00:00)$} $source_expires ignored source_date source_time]} {
                        set source_invalid 1
                    }
                    if {!$source_invalid} {
                        if {[catch {clock scan "$source_date $source_time GMT" -gmt 1} source_expiry] ||
                            [clock format $source_expiry -format {%Y-%m-%dT%H:%M:%SZ} -gmt 1] ne "${source_date}T${source_time}Z"} {
                            set source_invalid 1
                        }
                    }
                    if {$source_invalid} {
                        set swag_source_cache_mode "invalid"
                    } else {
                        set swag_source_cache_mode "observe"
                        set swag_source_cache_expiry $source_expiry
                        set source_owner [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] $source_owner]
                        set source_reason [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] $source_reason]
                        set swag_source_cache_context "matched=$source_name|owner=\"$source_owner\"|reason=\"$source_reason\"|expires=$source_expires"
                    }
                }
            }
        }
    }
    if {$swag_source_cache_mode eq "invalid"} {
        set swag_invalid_exception 1
        set diagnostic_count [table incr -notouch "swagwaf:v0.4:invalid-source:$state_scope"]
        if {$diagnostic_count == 1} {
            table timeout "swagwaf:v0.4:invalid-source:$state_scope" 60
            log local0. "SWAGWAF|SOURCE_POLICY_INVALID|$swag_ctx|action=enforce|policy=\"Invalid source exception\""
        }
    } elseif {$swag_source_cache_mode eq "observe" &&
              [clock seconds] < $swag_source_cache_expiry} {
        set swag_observe_mode 1
    }

    # === TRUSTED SOURCE CHECK ===
    set trusted_source_match ""
    set trusted_source_policy ""
    set proxy_is_client 0
    if {$static::trusted_sources_ready && $trusted_proxy} {
        if {$ip eq $peer} {
            set proxy_is_client 1
        } elseif {([string first ":" $ip] >= 0) == ([string first ":" $peer] >= 0)} {
            if {[catch {IP::addr $ip equals $peer} proxy_is_client]} {
                set compare_diag_key "swagwaf:v0.4:invalid-client-comparison:[virtual name]"
                if {[table incr -notouch $compare_diag_key] == 1} {
                    table timeout $compare_diag_key 60
                    log local0. "SWAGWAF|CLIENT_ADDRESS_COMPARE_INVALID|vip=[virtual name]|action=reject|policy=\"Client address comparison failed\""
                }
                HTTP::respond 503 content "{\"error\":\"invalid_security_policy\"}" "Content-Type" "application/json"
                return
            }
        }
    }
    if {$static::trusted_sources_ready && !$proxy_is_client} {
        set trusted_source_match [class match -name -- $ip equals $static::trusted_sources_dg]
        if {$trusted_source_match ne "" && !$swag_observe_mode && !$swag_invalid_exception} {
            set trusted_source_policy [class match -value -- $ip equals $static::trusted_sources_dg]
            if {$trusted_source_policy eq ""} {
                set trusted_source_policy "unspecified"
            }
            set trusted_source_policy [string map [list "|" "," "\r" " " "\n" " " "\"" "'"] $trusted_source_policy]
            set event_policy $trusted_source_policy
        }
    }

    # === RATE LIMITING ===
    if {$trusted_source_match ne "" && !$swag_observe_mode && !$swag_invalid_exception} {
        # Remove any state created before this IP became trusted. Do not return:
        # trusted sources must still pass through payload inspection below.
        table delete "swagwaf:v0.4:block:$state_scope"
        table delete "swagwaf:v0.4:viol:$state_scope"
        log local0. "SWAGWAF|TRUSTED_SOURCE|$swag_ctx|matched=$trusted_source_match|preference=$cross_vip_action|action=rate_limit_bypass|policy=\"$trusted_source_policy\""
    } else {
        # === CHECK IF IP IS BLOCKED ===
        # -notouch prevents blocked retries from extending the idle timeout.
<<<<<<< HEAD
        set block_key "swagwaf:v0.4:block:$state_scope"
        if {[table lookup -notouch $block_key] eq "1"} {
            set block_remaining [table timeout -remaining $block_key]
            if {$block_remaining ne "" && $block_remaining > 0} {
                call swagwaf_warn_multi_vip_block $state_client $settings_vip $swag_ctx $cross_vip_action 0
                log local0. "SWAGWAF|BLOCKED_REPEAT|$swag_ctx|preference=$cross_vip_action|action=local_block|policy=\"Active block; retry after $block_remaining secs\""
                HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Temporarily blocked for repeated abuse\",\n  \"retry_after\": $block_remaining\n}" "Content-Type" "application/json" "Retry-After" $block_remaining
                return
            }
        }
        if {!$swag_observe_mode} {
            set global_key "swagwaf:v0.4:global-block:$state_client"
            if {[table lookup -notouch $global_key] eq "1"} {
                set global_remaining [table timeout -remaining $global_key]
                if {$global_remaining ne "" && $global_remaining > 0} {
                    log local0. "SWAGWAF|GLOBAL_BLOCKED|$swag_ctx|preference=$cross_vip_action|action=global_block|policy=\"Active global block; retry after $global_remaining secs\""
                    HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Temporarily blocked for repeated abuse\",\n  \"retry_after\": $global_remaining\n}" "Content-Type" "application/json" "Retry-After" $global_remaining
                    return
                }
            }
=======
        if {[table lookup -notouch "swagwaf:v0.4:block:$state_scope"] eq "1"} {
            set block_remaining [table timeout -remaining "swagwaf:v0.4:block:$state_scope"]
            if {$block_remaining eq ""} { set block_remaining 0 }
            if {$block_remaining < 0} {
                log local0. "SWAGWAF|BLOCK_TIMER_INVALID|$swag_ctx|action=reject|policy=\"Block has no finite timeout\""
                HTTP::respond 503 content "{\"error\":\"invalid_security_policy\"}" "Content-Type" "application/json"
                return
            }
            log local0. "SWAGWAF|BLOCKED_REPEAT|$swag_ctx|policy=\"Active block; retry after $block_remaining secs\""
            HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Temporarily blocked for repeated abuse\",\n  \"retry_after\": $block_remaining\n}" "Content-Type" "application/json" "Retry-After" $block_remaining
            return
>>>>>>> origin/design/261218-age-gist-bridge
        }
        # === CLEANUP AND COUNT REQUEST TIMESTAMPS ===
        set req_count 0
        set oldest_ts ""
        foreach ts [table keys -subtable "swagwaf:v0.4:ts:$state_scope"] {
            if {$ts < $window_start} {
                table delete -subtable "swagwaf:v0.4:ts:$state_scope" $ts
            } else {
                set ts_count [table lookup -notouch -subtable "swagwaf:v0.4:ts:$state_scope" $ts]
                if {$ts_count ne ""} {
                    incr req_count $ts_count
                    if {$oldest_ts eq "" || $ts < $oldest_ts} {
                        set oldest_ts $ts
                    }
                }
            }
        }
        if {$req_count >= $max_requests} {
            set retry_after_ms [expr {$window_ms - ($now - $oldest_ts)}]
            set retry_after [expr {($retry_after_ms + 999) / 1000}]
            if {$retry_after < 1} {
                set retry_after 1
            }
            # Record violation
            if {$swag_observe_mode} {
                set violation_key "swagwaf:v0.4:observe-viol:$state_scope"
<<<<<<< HEAD
                table add $violation_key 0 $violation_window_seconds $violation_window_seconds
                set v [table incr -notouch $violation_key]
=======
                # Initialize once; later increments must not extend the first violation's window.
                table add -notouch $violation_key 0 $violation_window_seconds $violation_window_seconds
                set v [table incr -notouch -mustexist $violation_key]
                if {$v eq ""} {
                    log local0. "SWAGWAF|VIOLATION_STATE_EXPIRED|$swag_ctx|action=reject|policy=\"Violation state expired during update\""
                    HTTP::respond 503 content "{\"error\":\"violation_state_expired\"}" "Content-Type" "application/json"
                    return
                }
>>>>>>> origin/design/261218-age-gist-bridge
                log local0. "SWAGWAF|WOULD_THROTTLE|$swag_ctx|$swag_source_cache_context|violations=$v|policy=\"Rate observe\""
                if {$v >= $violation_threshold} {
                    log local0. "SWAGWAF|WOULD_BLOCK|$swag_ctx|$swag_source_cache_context|violations=$v|reason=rate_limit|policy=\"Rate observe\""
                }
            } else {
                set violation_key "swagwaf:v0.4:viol:$state_scope"
<<<<<<< HEAD
                table add $violation_key 0 $violation_window_seconds $violation_window_seconds
                set v [table incr -notouch $violation_key]
                if {$v >= $violation_threshold} {
                    table add $block_key 1 $block_seconds $block_seconds
                    set block_remaining [table timeout -remaining $block_key]
                    if {$block_remaining eq "" || $block_remaining < 0} {
                        set block_remaining $block_seconds
                    }
                    call swagwaf_warn_multi_vip_block $state_client $settings_vip $swag_ctx $cross_vip_action 1
                    log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=rate_limit|preference=$cross_vip_action|action=local_block|policy=\"Exceeded $req_count >= $max_requests; blocked $block_remaining secs after $v viol\""
=======
                table add -notouch $violation_key 0 $violation_window_seconds $violation_window_seconds
                set v [table incr -notouch -mustexist $violation_key]
                if {$v eq ""} {
                    log local0. "SWAGWAF|VIOLATION_STATE_EXPIRED|$swag_ctx|action=reject|policy=\"Violation state expired during update\""
                    HTTP::respond 503 content "{\"error\":\"violation_state_expired\"}" "Content-Type" "application/json"
                    return
                }
                if {$v >= $violation_threshold} {
                    # Block IP temporarily
                    set block_key "swagwaf:v0.4:block:$state_scope"
                    table add -notouch $block_key 1 $block_seconds $block_seconds
                    set block_remaining [table timeout -remaining $block_key]
                    if {$block_remaining eq ""} { set block_remaining 0 }
                    if {$block_remaining < 0} {
                        log local0. "SWAGWAF|BLOCK_TIMER_INVALID|$swag_ctx|action=reject|policy=\"Block has no finite timeout\""
                        HTTP::respond 503 content "{\"error\":\"invalid_security_policy\"}" "Content-Type" "application/json"
                        return
                    }
                    log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=rate_limit|policy=\"Exceeded $req_count >= $max_requests; block remaining $block_remaining secs after $v viol\""
>>>>>>> origin/design/261218-age-gist-bridge
                    HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Blocked for repeated abuse\",\n  \"retry_after\": $block_remaining\n}" "Content-Type" "application/json" "Retry-After" $block_remaining
                    return
                }
                log local0. "SWAGWAF|RATE_LIMITED|$swag_ctx|req_count=$req_count|violations=$v|policy=\"Exceeded $req_count >= $max_requests in $window_seconds secs\""
                HTTP::respond 429 content "{\n  \"error\": \"rate_limit_exceeded\",\n  \"message\": \"Too many requests - slow down\",\n  \"retry_after\": $retry_after\n}" "Content-Type" "application/json" "Retry-After" $retry_after
                return
            }
        }
        # === COUNT THIS REQUEST AT ITS TIMESTAMP ===
        table incr -subtable "swagwaf:v0.4:ts:$state_scope" $now
        table timeout -subtable "swagwaf:v0.4:ts:$state_scope" $now $window_seconds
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
    set xff [HTTP::header "x-forwarded-for"]
    if {$swag_observe_mode} {
        set violation_key "swagwaf:v0.4:observe-viol:$state_scope"
    } else {
        set violation_key "swagwaf:v0.4:viol:$state_scope"
    }

    # === PRIMARY: Data Group-Based Injection Detection ===
    # DG name referenced via variable to bypass BIG-IP link-time validation.
    # class match -name returns the matched key; -value returns the threat level.
    # dg_jailbreak_ready confirmed at RULE_INIT - no catch needed here.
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
<<<<<<< HEAD
            table add $violation_key 0 $violation_window_seconds $violation_window_seconds
            set v [table incr -notouch $violation_key 3]
=======
            table add -notouch $violation_key 0 $violation_window_seconds $violation_window_seconds
            set v [table incr -notouch -mustexist $violation_key 3]
            if {$v eq ""} {
                log local0. "SWAGWAF|VIOLATION_STATE_EXPIRED|$swag_ctx|action=reject|policy=\"Violation state expired during update\""
                HTTP::respond 503 content "{\"error\":\"violation_state_expired\"}" "Content-Type" "application/json"
                return
            }
>>>>>>> origin/design/261218-age-gist-bridge
            if {$v >= $violation_threshold} {
                if {$swag_observe_mode} {
                    log local0. "SWAGWAF|WOULD_BLOCK|$swag_ctx|$swag_source_cache_context|violations=$v|reason=injection_threshold|policy=\"Rate observe\""
                } else {
<<<<<<< HEAD
                    table add "swagwaf:v0.4:block:$state_scope" 1 $block_seconds $block_seconds
                    call swagwaf_warn_multi_vip_block $state_client $settings_vip $swag_ctx $cross_vip_action 1
                    log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=injection_threshold|preference=$cross_vip_action|action=local_block|policy=\"Malicious Payload; Threat Level: $threat_level; blocked $block_seconds secs\""
=======
                    table add -notouch "swagwaf:v0.4:block:$state_scope" 1 $block_seconds $block_seconds
                    log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=injection_threshold|policy=\"Malicious Payload; Threat Level: $threat_level; blocked $block_seconds secs\""
>>>>>>> origin/design/261218-age-gist-bridge
                }
                HTTP::respond 403 content "{\n  \"error\": \"forbidden\",\n  \"message\": \"Malicious payload detected\"\n}" "Content-Type" "application/json"
                return
            }
            HTTP::respond 403 content "{\n  \"error\": \"forbidden\",\n  \"message\": \"Request rejected by security policy\"\n}" "Content-Type" "application/json"
            return
        } elseif {$threat_level eq "MEDIUM"} {
<<<<<<< HEAD
            table add $violation_key 0 $violation_window_seconds $violation_window_seconds
            set v [table incr -notouch $violation_key 1]
=======
            table add -notouch $violation_key 0 $violation_window_seconds $violation_window_seconds
            set v [table incr -notouch -mustexist $violation_key 1]
            if {$v eq ""} {
                log local0. "SWAGWAF|VIOLATION_STATE_EXPIRED|$swag_ctx|action=reject|policy=\"Violation state expired during update\""
                HTTP::respond 503 content "{\"error\":\"violation_state_expired\"}" "Content-Type" "application/json"
                return
            }
>>>>>>> origin/design/261218-age-gist-bridge
            HTTP::respond 400 content "{\n  \"error\": \"invalid_request\",\n  \"message\": \"Request rejected by security policy\"\n}" "Content-Type" "application/json"
            return
        } else {
            # LOW: always log - ISA wants visibility on all security signals regardless of debug mode
            log local0. "SWAGWAF|LOW_RISK|$swag_ctx|phrase=\"$matched_phrase\"|policy=\"Threat Level: LOW\""
            return
        }
    }

    # === FALLBACK: Static Pattern Check ===
    # Used when dg_swagwaf_jailbreak_patterns data group is not configured on this BIG-IP.
    foreach pattern $static::injection_patterns {
        if {[string match -nocase "*$pattern*" $payload_lower]} {
            log local0. "SWAGWAF|INJECTION_ATTEMPT|$swag_ctx|phrase=\"$pattern\"|threat=HIGH|dg=static_fallback|policy=\"Threat Level: HIGH\""
<<<<<<< HEAD
            table add $violation_key 0 $violation_window_seconds $violation_window_seconds
            set v [table incr -notouch $violation_key 3]
=======
            table add -notouch $violation_key 0 $violation_window_seconds $violation_window_seconds
            set v [table incr -notouch -mustexist $violation_key 3]
            if {$v eq ""} {
                log local0. "SWAGWAF|VIOLATION_STATE_EXPIRED|$swag_ctx|action=reject|policy=\"Violation state expired during update\""
                HTTP::respond 503 content "{\"error\":\"violation_state_expired\"}" "Content-Type" "application/json"
                return
            }
>>>>>>> origin/design/261218-age-gist-bridge
            if {$v >= $violation_threshold} {
                if {$swag_observe_mode} {
                    log local0. "SWAGWAF|WOULD_BLOCK|$swag_ctx|$swag_source_cache_context|violations=$v|reason=injection_threshold|dg=static_fallback|policy=\"Rate observe\""
                } else {
<<<<<<< HEAD
                    table add "swagwaf:v0.4:block:$state_scope" 1 $block_seconds $block_seconds
                    call swagwaf_warn_multi_vip_block $state_client $settings_vip $swag_ctx $cross_vip_action 1
                    log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=injection_threshold|dg=static_fallback|preference=$cross_vip_action|action=local_block|policy=\"Malicious Payload; Threat Level: HIGH; blocked $block_seconds secs\""
=======
                    table add -notouch "swagwaf:v0.4:block:$state_scope" 1 $block_seconds $block_seconds
                    log local0. "SWAGWAF|BLOCKED|$swag_ctx|violations=$v|reason=injection_threshold|dg=static_fallback|policy=\"Malicious Payload; Threat Level: HIGH; blocked $block_seconds secs\""
>>>>>>> origin/design/261218-age-gist-bridge
                }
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
    if {[info exists swag_canary_build_header] && $swag_canary_build_header} {
        HTTP::header remove "X-SwagWAF-Build"
        HTTP::header insert "X-SwagWAF-Build" "v0.4.1-rc.261222.2"
    }
 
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