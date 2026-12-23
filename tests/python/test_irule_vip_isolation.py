#!/usr/bin/env python3
# --------------------------------------------------------------------------
# SCRIPT:   test_irule_vip_isolation.py
# --------------------------------------------------------------------------
# ABSTRACT: Exercise per-VIP iRule state isolation using local Tcl stubs.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED: 261223 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# --------------------------------------------------------------------------

import os
from pathlib import Path
import subprocess
import unittest


IRULE = Path(__file__).resolve().parents[2] / "src" / "iRule-SwagWAF.tcl"

TCL_SETUP = r"""
namespace eval static {}
namespace eval IP {}
namespace eval TCP {}
namespace eval HTTP {}
proc when {event body} { set ::events($event) $body }
set ::messages {}
proc log {args} { lappend ::messages [lindex $args end] }
proc virtual {arg} { return $::vip }
proc IP::client_addr {} { return "192.0.2.10" }
proc IP::local_addr {} { return "192.0.2.20" }
proc IP::remote_addr {} { return "192.0.2.10" }
proc IP::addr {address operation other} {
    if {$operation ne "equals" ||
        ![regexp {^[0-9a-fA-F:.]+$} $address] ||
        ![regexp {^[0-9a-fA-F:.]+$} $other]} {
        error "invalid synthetic IP address"
    }
    return [string equal -nocase $address $other]
}
proc TCP::client_port {} { return 12345 }
proc TCP::local_port {} { return 443 }
proc HTTP::method {} { return "GET" }
set ::uri "/"
proc HTTP::uri {} { return $::uri }
proc HTTP::payload {} { return "synthetic malicious payload" }
set ::headers [dict create]
proc HTTP::header {args} {
    set operation [lindex $args 0]
    if {$operation eq "remove"} {
        set name [string tolower [lindex $args 1]]
        if {[dict exists $::headers $name]} { dict unset ::headers $name }
        return
    }
    if {$operation eq "insert"} {
        dict lappend ::headers [string tolower [lindex $args 1]] [lindex $args 2]
        return
    }
    if {$operation eq "values" || $operation eq "count"} {
        set name [string tolower [lindex $args 1]]
        if {![dict exists $::headers $name]} {
            if {$operation eq "count"} { return 0 }
            return {}
        }
        set values [dict get $::headers $name]
        if {$operation eq "count"} { return [llength $values] }
        if {[llength $values] == 1} { return [lindex $values 0] }
        return $values
    }
    set name [string tolower $operation]
    if {![dict exists $::headers $name]} { return "" }
    return [lindex [dict get $::headers $name] end]
}
proc HTTP::respond {status args} {
    set ::status $status
    set ::response_args $args
}
set ::groups [dict create]
proc class {operation args} {
    if {$operation eq "exists"} {
        return [dict exists $::groups [lindex $args 0]]
    }
    if {$operation eq "type"} {
        return [dict get $::groups [lindex $args 0] type]
    }
    if {$operation ne "match"} { error "unsupported class operation: $operation" }
    set option [lindex $args 0]
    set group [lindex $args end]
    if {![dict exists $::groups $group]} { return "" }
    if {[dict exists $::groups $group records]} {
        set key [lindex $args end-2]
        if {![dict exists $::groups $group records $key]} { return "" }
        if {$option eq "-name"} { return $key }
        if {$option eq "-value"} { return [dict get $::groups $group records $key] }
        error "unsupported string group operation: $option"
    }
    if {[dict exists $::groups $group matches] &&
        [lsearch -exact [dict get $::groups $group matches] [lindex $args end-2]] < 0} {
        if {$option ni {-name -value -element}} { return 0 }
        return ""
    }
    set name [dict get $::groups $group name]
    set data [dict get $::groups $group data]
    switch -- $option {
        -name { return $name }
        -value { return $data }
        -element { return [list $name $data] }
        default { return 1 }
    }
}
set ::entries [dict create]
set ::expiry [dict create]
set ::table_now 0
proc table {operation args} {
    set subtable ""
    set remaining 0
    set mustexist 0
    while {[llength $args] && [string index [lindex $args 0] 0] eq "-"} {
        set option [lindex $args 0]
        set args [lrange $args 1 end]
        switch -- $option {
            -subtable {
                set subtable [lindex $args 0]
                set args [lrange $args 1 end]
            }
            -notouch {}
            -remaining { set remaining 1 }
            -mustexist { set mustexist 1 }
            default { error "unsupported table option: $option" }
        }
    }
    set key [lindex $args 0]
    if {[dict exists $::expiry $subtable $key] &&
        [dict get $::expiry $subtable $key] <= $::table_now} {
        dict unset ::entries $subtable $key
        dict unset ::expiry $subtable $key
    }
    switch -- $operation {
        keys {
            if {![dict exists $::entries $subtable]} { return {} }
            return [dict keys [dict get $::entries $subtable]]
        }
        lookup {
            if {![dict exists $::entries $subtable $key]} { return "" }
            return [dict get $::entries $subtable $key]
        }
        set {
            set value [lindex $args 1]
            dict set ::entries $subtable $key $value
            if {[llength $args] > 2} {
                dict set ::expiry $subtable $key [expr {$::table_now + [lindex $args 2]}]
            }
            return $value
        }
        add {
            if {[dict exists $::entries $subtable $key]} {
                return [dict get $::entries $subtable $key]
            }
            set value [lindex $args 1]
            dict set ::entries $subtable $key $value
            if {[llength $args] > 2} {
                dict set ::expiry $subtable $key [expr {$::table_now + [lindex $args 2]}]
            }
            return $value
        }
        delete {
            if {[dict exists $::entries $subtable $key]} {
                dict unset ::entries $subtable $key
            }
            if {[dict exists $::expiry $subtable $key]} {
                dict unset ::expiry $subtable $key
            }
            return
        }
        incr {
            set delta [expr {[llength $args] > 1 ? [lindex $args 1] : 1}]
            if {![dict exists $::entries $subtable $key]} {
                if {$mustexist} { return "" }
                dict set ::entries $subtable $key 0
            }
            set value [dict get $::entries $subtable $key]
            incr value $delta
            dict set ::entries $subtable $key $value
            return $value
        }
        timeout {
            if {![dict exists $::entries $subtable $key]} { return "" }
            if {$remaining} {
                if {![dict exists $::expiry $subtable $key]} { return -1 }
                return [expr {[dict get $::expiry $subtable $key] - $::table_now}]
            }
            if {[llength $args] > 1} {
                dict set ::expiry $subtable $key [expr {$::table_now + [lindex $args 1]}]
            }
            return
        }
        default { error "unsupported table operation: $operation" }
    }
}
source $::env(SWAGWAF_TEST_RULE)
set static::max_requests 1
set static::window_ms 2000
set static::window_seconds 2
set static::violation_threshold 1
set static::violation_window_seconds 30
set static::block_seconds 600
set static::trusted_sources_ready 0
set static::trusted_proxies_ready 0
set static::trusted_proxies_dg /Common/dg_swagwaf_trusted_proxies
set static::dg_jailbreak_ready 0
set static::injection_patterns {"synthetic malicious payload"}
set static::debug 0
set ::swag_ctx "synthetic"
set ::swag_observe_mode 0
proc request {vip event} {
    set ::vip $vip
    set ::status 200
    set body $::events($event)
    if {$event eq "HTTP_REQUEST"} {
        set end [string first "# === AI-SPECIFIC: PROMPT INJECTION DETECTION ===" $body]
        if {$end < 0} { error "rate section boundary not found" }
        set body [string range $body 0 [expr {$end - 1}]]
    }
    set code [catch {uplevel #0 $body} result options]
    if {$code != 0 && $code != 2} { return -options $options $result }
    return $::status
}
"""


class VipIsolationTests(unittest.TestCase):
    def run_tcl(self, scenario):
        result = subprocess.run(
            ["tclsh"],
            input=TCL_SETUP + "\n" + scenario,
            text=True,
            capture_output=True,
            env={**os.environ, "SWAGWAF_TEST_RULE": str(IRULE)},
            check=False,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout.strip()

    def test_block_retry_reports_remaining_and_payload_does_not_extend_it(self):
        output = self.run_tcl(
            'request /Common/app-a HTTP_REQUEST\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set ::table_now 100\n'
            'set retry [request /Common/app-a HTTP_REQUEST]\n'
            'regexp {"retry_after": ([0-9]+)} [lindex $::response_args 1] _ body_remaining\n'
            'set header_remaining [lindex $::response_args end]\n'
            'set payload [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'set key "swagwaf:v0.4:block:$state_scope"\n'
            'set after_payload [table timeout -remaining $key]\n'
            'set ::table_now 600\n'
            'puts "$first $retry $body_remaining $header_remaining $payload $after_payload '
            '[table lookup -notouch $key]"'
        )
        self.assertEqual(output, "429 429 500 500 403 500")

    def test_violation_window_starts_at_first_payload_violation(self):
        output = self.run_tcl(
            'set static::max_requests 100\n'
            'set static::violation_threshold 100\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set results {}\n'
            'foreach mode {0 1} {\n'
            '    set ::table_now 0\n'
            '    set swag_observe_mode $mode\n'
            '    request /Common/app-a HTTP_REQUEST_DATA\n'
            '    set ::table_now 20\n'
            '    request /Common/app-a HTTP_REQUEST_DATA\n'
            '    set prefix [expr {$mode ? "observe-viol" : "viol"}]\n'
            '    set key "swagwaf:v0.4:$prefix:$state_scope"\n'
            '    lappend results [table lookup -notouch $key] [table timeout -remaining $key]\n'
            '    set ::table_now 30\n'
            '    request /Common/app-a HTTP_REQUEST_DATA\n'
            '    lappend results [table lookup -notouch $key] [table timeout -remaining $key]\n'
            '}\n'
            'puts $results'
        )
        self.assertEqual(output, "6 10 3 30 6 10 3 30")

    def test_rate_violation_window_does_not_slide(self):
        output = self.run_tcl(
            'set static::window_ms 60000\n'
            'set static::violation_threshold 100\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set ::table_now 20\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set key "swagwaf:v0.4:viol:$state_scope"\n'
            'set results [list [table lookup -notouch $key] [table timeout -remaining $key]]\n'
            'set ::table_now 30\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'lappend results [table lookup -notouch $key] [table timeout -remaining $key]\n'
            'puts $results'
        )
        self.assertEqual(output, "2 10 1 30")

    def test_medium_injection_uses_fixed_violation_window(self):
        output = self.run_tcl(
            'set static::max_requests 100\n'
            'set static::dg_jailbreak_ready 1\n'
            'set static::dg_name /Common/patterns\n'
            'dict set ::groups /Common/patterns [dict create name synthetic data MEDIUM]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST_DATA\n'
            'set ::table_now 20\n'
            'request /Common/app-a HTTP_REQUEST_DATA\n'
            'set key "swagwaf:v0.4:viol:$state_scope"\n'
            'puts "[table lookup -notouch $key] [table timeout -remaining $key]"'
        )
        self.assertEqual(output, "2 10")

    def test_indefinite_block_is_not_reported_as_a_finite_retry(self):
        output = self.run_tcl(
            'set key "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]"\n'
            'dict set ::entries {} $key 1\n'
            'set result [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$result [llength [lsearch -all -inline $::messages *BLOCK_TIMER_INVALID*]]"'
        )
        self.assertEqual(output, "503 1")

    def test_expired_violation_during_update_rejects_without_recreating_state(self):
        output = self.run_tcl(
            'set static::max_requests 100\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'rename table original_table\n'
            'proc table {operation args} {\n'
            '    if {$operation eq "incr" && [lindex $args 1] eq "-mustexist"} {\n'
            '        original_table delete [lindex $args 2]\n'
            '    }\n'
            '    return [original_table $operation {*}$args]\n'
            '}\n'
            'set result [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'puts "$result [llength [lsearch -all -inline $::messages *VIOLATION_STATE_EXPIRED*]]"'
        )
        self.assertEqual(output, "503 1")

    def test_direct_spoof_is_ignored_and_all_aliases_are_replaced(self):
        output = self.run_tcl(
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'dict set ::headers x-forwarded-for [list "203.0.113.21"]\n'
            'dict set ::headers x-forward-for [list "203.0.113.22" "203.0.113.23"]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'puts "[HTTP::header x-forwarded-for] [HTTP::header x-forward-for] '
            '[HTTP::header x-custom-xff] [HTTP::header count x-forward-for]"'
        )
        self.assertEqual(output, "192.0.2.10 192.0.2.10 192.0.2.10 1")

    def test_unmatched_peer_cannot_use_client_header(self):
        output = self.run_tcl(
            'dict set ::groups $static::trusted_proxies_dg '
            '[dict create type ip name 192.0.2.11 data {} matches {192.0.2.11}]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'puts "$true_client $identity_source [HTTP::header x-forwarded-for]"'
        )
        self.assertEqual(output, "192.0.2.10 peer 192.0.2.10")

    def test_wrong_proxy_group_type_rejects_with_bounded_diagnostic(self):
        output = self.run_tcl(
            'dict set ::groups $static::trusted_proxies_dg '
            '[dict create type string records [dict create 192.0.2.10 {}]]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'set a [request /Common/app-a HTTP_REQUEST]\n'
            'set b [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$a $b [llength [lsearch -all -inline $::messages *PROXY_POLICY_INVALID*]]"'
        )
        self.assertEqual(output, "503 503 1")

    def test_proxy_group_lookup_failure_rejects(self):
        output = self.run_tcl(
            'dict set ::groups $static::trusted_proxies_dg '
            '[dict create type ip name 192.0.2.10 data {}]\n'
            'rename class original_class\n'
            'proc class {operation args} {\n'
            '    if {$operation eq "match" && [lindex $args end] eq $::static::trusted_proxies_dg} '
            '{ error "synthetic lookup error" }\n'
            '    return [original_class $operation {*}$args]\n'
            '}\n'
            'puts "[request /Common/app-a HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages *PROXY_POLICY_INVALID*]]"'
        )
        self.assertEqual(output, "503 1")

    def test_trusted_proxy_resolves_each_client_and_isolates_rate_state(self):
        output = self.run_tcl(
            'set static::trusted_proxies_ready 1\n'
            'set static::trusted_proxies_dg /Common/proxies\n'
            'dict set ::groups /Common/proxies [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set alias [HTTP::header x-forward-for]\n'
            'dict set ::headers x-client-ip [list "203.0.113.21"]\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'puts "$first $alias $second [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 203.0.113.20 200 429")

    def test_equivalent_ipv6_clients_share_rate_violations_and_block_per_vip(self):
        output = self.run_tcl(
            'set static::violation_threshold 2\n'
            'dict set ::groups $static::trusted_proxies_dg '
            '[dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
            'set results {}\n'
            'foreach client {2001:db8::a 2001:0DB8:0:0:0:0:0:000A 2001:db8:0::A 2001:db8::0a} {\n'
            '    dict set ::headers x-client-ip [list $client]\n'
            '    lappend results [request /Common/app-a HTTP_REQUEST]\n'
            '}\n'
            'lappend results [llength [lsearch -all -inline $::messages *BLOCKED_REPEAT*]]\n'
            'lappend results [request /Common/app-b HTTP_REQUEST] [HTTP::header x-forwarded-for]\n'
            'dict set ::headers x-client-ip [list 2001:db8::b]\n'
            'lappend results [request /Common/app-a HTTP_REQUEST]\n'
            'puts $results'
        )
        self.assertEqual(output, "200 429 429 429 1 200 2001:db8::0a 200")

    def test_ipv6_payload_state_preserves_route_domain_and_address_family(self):
        output = self.run_tcl(
            'rename IP::client_addr IP::original_client_addr\n'
            'proc IP::client_addr {} { return $::client }\n'
            'set static::max_requests 100\n'
            'set client ::ffff:192.0.2.20%7\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set results [list [request /Common/app-a HTTP_REQUEST_DATA]]\n'
            'foreach client {0:0:0:0:0:FFFF:C000:0214%7 ::ffff:192.0.2.20%8 192.0.2.20%7} {\n'
            '    lappend results [request /Common/app-a HTTP_REQUEST]\n'
            '}\n'
            'puts $results'
        )
        self.assertEqual(output, "403 429 200 200")

    def test_trusted_proxy_invalid_header_uses_peer_with_bounded_diagnostic(self):
        output = self.run_tcl(
            'set static::trusted_proxies_ready 1\n'
            'set static::trusted_proxies_dg /Common/proxies\n'
            'dict set ::groups /Common/proxies [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
            'dict set ::headers x-client-ip [list bad bad]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first $second [HTTP::header x-forward-for] '
            '[llength [lsearch -all -inline $::messages *INVALID_CLIENT_IP*]]"'
        )
        self.assertEqual(output, "200 429 192.0.2.10 1")

    def test_proxy_does_not_inherit_peer_trusted_source_bypass(self):
        output = self.run_tcl(
            'set static::trusted_sources_ready 1\n'
            'set static::trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted [dict create type ip name 192.0.2.10 data test matches {192.0.2.10}]\n'
            'dict set ::groups $static::trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 429")

    def test_proxy_ipv6_peer_spelling_does_not_grant_trusted_bypass(self):
        output = self.run_tcl(
            'rename IP::client_addr IP::original_client_addr\n'
            'proc IP::client_addr {} { return "2001:db8::10" }\n'
            'rename IP::addr IP::original_addr\n'
            'proc IP::addr {address operation other} {\n'
            '    if {$address eq "2001:0db8:0:0:0:0:0:10" && $other eq "2001:db8::10"} { return 1 }\n'
            '    return [IP::original_addr $address $operation $other]\n'
            '}\n'
            'set static::trusted_sources_ready 1\n'
            'set static::trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted [dict create type ip name 2001:db8::10 '
            'data test matches {2001:0db8:0:0:0:0:0:10}]\n'
            'dict set ::groups $static::trusted_proxies_dg '
            '[dict create type ip name 2001:db8::10 data {} matches {2001:db8::10}]\n'
            'dict set ::headers x-client-ip [list "2001:0db8:0:0:0:0:0:10"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 429")

    def test_proxy_address_comparison_error_rejects_with_bounded_diagnostic(self):
        output = self.run_tcl(
            'rename IP::addr IP::original_addr\n'
            'proc IP::addr {address operation other} {\n'
            '    if {$address ne $other} { error "synthetic comparison failure" }\n'
            '    return [IP::original_addr $address $operation $other]\n'
            '}\n'
            'set static::trusted_sources_ready 1\n'
            'set static::trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted '
            '[dict create type ip name 192.0.2.10 data test]\n'
            'dict set ::groups $static::trusted_proxies_dg '
            '[dict create type ip name 192.0.2.10 data {}]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first $second [llength [lsearch -all -inline $::messages *CLIENT_ADDRESS_COMPARE_INVALID*]]"'
        )
        self.assertEqual(output, "503 503 1")

    def test_proxy_clients_have_separate_payload_block_state(self):
        output = self.run_tcl(
            'set static::max_requests 100\n'
            'dict set ::groups $static::trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set payload [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'dict set ::headers x-client-ip [list "203.0.113.21"]\n'
            'set other [request /Common/app-a HTTP_REQUEST]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'puts "$payload $other [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "403 200 429")

    def test_proxy_source_exception_applies_to_resolved_client_only(self):
        output = self.run_tcl(
            'dict set ::groups $static::trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 203.0.113.20 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z" matches {203.0.113.20}]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'set a [request /Common/app-a HTTP_REQUEST]\n'
            'set b [request /Common/app-a HTTP_REQUEST]\n'
            'dict set ::headers x-client-ip [list "203.0.113.21"]\n'
            'set c [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$a $b $c [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 200 200 429")

    def test_trusted_proxy_valid_ipv6_and_missing_input(self):
        output = self.run_tcl(
            'dict set ::groups $static::trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
            'dict set ::headers x-client-ip [list "2001:db8::20"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set selected [HTTP::header x-forward-for]\n'
            'dict unset ::headers x-client-ip\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first $selected $second [HTTP::header x-forward-for] '
            '[llength [lsearch -all -inline $::messages *INVALID_CLIENT_IP*]]"'
        )
        self.assertEqual(output, "200 2001:db8::20 200 192.0.2.10 1")

    def test_settings_inherit_shared_and_sparse_vip_override(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create max_requests 2]]\n'
            'dict set ::groups /Common/app-a_DG '
            '[dict create type string records [dict create max_requests 3]]\n'
            'puts "[request /Common/app-a HTTP_REQUEST] [request /Common/app-a HTTP_REQUEST] '
            '[request /Common/app-b HTTP_REQUEST] [request /Common/app-b HTTP_REQUEST] '
            '[request /Common/app-b HTTP_REQUEST] [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 200 200 200 429 200")

    def test_empty_setting_inherits_and_invalid_setting_rejects(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create max_requests 2]]\n'
            'dict set ::groups /Common/app-a_DG '
            '[dict create type string records [dict create max_requests {}]]\n'
            'set a [request /Common/app-a HTTP_REQUEST]\n'
            'set b [request /Common/app-a HTTP_REQUEST]\n'
            'dict set ::groups /Common/app-b_DG '
            '[dict create type string records [dict create max_requests 0]]\n'
            'set c [request /Common/app-b HTTP_REQUEST]\n'
            'set d [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$a $b $c $d [llength [lsearch -all -inline $::messages *SETTINGS_INVALID*]]"'
        )
        self.assertEqual(output, "200 200 503 503 1")

    def test_settings_cache_override_refresh_and_block_retention(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'set ::now 100000\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return $::now }\n'
            '    if {$subcommand eq "seconds"} { return [expr {$::now / 1000}] }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create max_requests 1 settings_cache_ms 5000]]\n'
            'dict set ::groups /Common/app-a_DG '
            '[dict create type string records [dict create settings_cache_ms 2000]]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set blocked [request /Common/app-a HTTP_REQUEST]\n'
            'dict set ::groups /Common/dg_swagwaf_defaults records max_requests 100\n'
            'set ::now 101000\n'
            'set cached [request /Common/app-a HTTP_REQUEST]\n'
            'set ::now 102000\n'
            'set retained [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first $blocked $cached $retained $max_requests [dict get $swag_settings_cache settings_cache_ms]"'
        )
        self.assertEqual(output, "200 429 429 429 100 2000")

    def test_wrong_type_settings_group_rejects_without_changing_other_vip(self):
        output = self.run_tcl(
            'dict set ::groups /Common/app-a_DG [dict create type ip name 192.0.2.0 data {}]\n'
            'puts "[request /Common/app-a HTTP_REQUEST] [request /Common/app-b HTTP_REQUEST]"'
        )
        self.assertEqual(output, "503 200")

    def test_deleted_override_inherits_after_cache_refresh(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'set ::now 100000\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return $::now }\n'
            '    if {$subcommand eq "seconds"} { return [expr {$::now / 1000}] }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create max_requests 5]]\n'
            'dict set ::groups /Common/app-a_DG '
            '[dict create type string records [dict create max_requests 10]]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'dict unset ::groups /Common/app-a_DG\n'
            'set ::now 100999\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set before $max_requests\n'
            'set ::now 101000\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'puts "$before $max_requests"'
        )
        self.assertEqual(output, "10 5")

    def test_forwarded_xff_client_is_logged_and_sent_to_backend(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for '
            '[list "203.0.113.20, 198.51.100.40"]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header x-forwarded-for] '
            '[HTTP::header X-Custom-XFF] '
            '[expr {[string first {|true_client=192.0.2.10|xff=192.0.2.10|} $::swag_ctx] >= 0}] '
            '[expr {[string first {|identity_source=peer|identity_trust=transport_peer|} $::swag_ctx] >= 0}]"'
        )
        self.assertEqual(output, "200 192.0.2.10 192.0.2.10 1 1")

    def test_missing_forwarded_client_uses_peer_in_log_and_headers(self):
        output = self.run_tcl(
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header x-forwarded-for] '
            '[HTTP::header X-Custom-XFF] '
            '[expr {[string first {|true_client=192.0.2.10|xff=192.0.2.10|} $::swag_ctx] >= 0}] '
            '[expr {[string first {|identity_source=peer|identity_trust=transport_peer|} $::swag_ctx] >= 0}]"'
        )
        self.assertEqual(output, "200 192.0.2.10 192.0.2.10 1 1")

    def test_forwarded_claim_does_not_change_rate_enforcement_peer(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for [list "203.0.113.20"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'dict set ::headers x-forwarded-for [list "203.0.113.21"]\n'
            'puts "$first [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 429")

    def test_ipv6_forwarded_client_and_duplicate_headers_are_normalized(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for '
            '[list "2001:db8::20, 198.51.100.40" "203.0.113.99"]\n'
            'dict set ::headers x-custom-xff [list "203.0.113.1" "203.0.113.2"]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header count x-forwarded-for] '
            '[HTTP::header x-forwarded-for] [HTTP::header count x-custom-xff] '
            '[HTTP::header x-custom-xff] '
            '[expr {[string first {|true_client=2001:db8::20|xff=2001:db8::20|} $::swag_ctx] >= 0}]"'
        )
        self.assertEqual(output, "200 1 192.0.2.10 1 192.0.2.10 0")

    def test_invalid_forwarded_value_falls_back_with_diagnostic(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for [list "not-an-ip"]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header x-forwarded-for] '
            '[expr {[string first {|true_client=192.0.2.10|xff=192.0.2.10|} $::swag_ctx] >= 0}] '
            '[llength [lsearch -all -inline $::messages *INVALID_CLIENT_IP*]]"'
        )
        self.assertEqual(output, "200 192.0.2.10 1 0")

    def test_malformed_header_value_does_not_break_request(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for [list [format %c 123]]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header x-forwarded-for] '
            '[llength [lsearch -all -inline $::messages *INVALID_CLIENT_IP*]]"'
        )
        self.assertEqual(output, "200 192.0.2.10 0")

    def test_client_identity_event_is_emitted_for_clean_request(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for [list "203.0.113.20"]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status '
            '[llength [lsearch -all -inline $::messages *CLIENT_IDENTITY*true_client=192.0.2.10*xff=192.0.2.10*]]"'
        )
        self.assertEqual(output, "200 1")

    def test_identity_log_bounds_forwarded_chain_and_request_uri(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for '
            '[list "203.0.113.20, [string repeat x 400]"]\n'
            'set ::uri "/[string repeat y 400]"\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'regexp {\\|client_xff=([^|]*)} $::swag_ctx -> logged_xff\n'
            'regexp {\\|uri=([^|]*)} $::swag_ctx -> logged_uri\n'
            'puts "$status [string length $logged_xff] [string length $logged_uri] '
            '[string match {* (truncated)} $logged_xff] '
            '[string match {* (truncated)} $logged_uri]"'
        )
        self.assertEqual(output, "200 256 256 1 1")

    def test_rate_state_is_isolated_between_vips(self):
        output = self.run_tcl(
            'puts "[request /Common/app HTTP_REQUEST] '
            '[request /Other/app HTTP_REQUEST] '
            '[request /Common/app HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 200 429")

    def test_injection_block_does_not_block_another_vip(self):
        output = self.run_tcl(
            'request /Common/app-a HTTP_REQUEST\n'
            'puts "[request /Common/app-a HTTP_REQUEST_DATA] '
            '[request /Common/app-b HTTP_REQUEST]"'
        )
        self.assertEqual(output, "403 200")

    def test_injection_violations_are_isolated_between_vips(self):
        output = self.run_tcl(
            'set static::violation_threshold 5\n'
            'set static::max_requests 100\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set a [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set b [request /Common/app-b HTTP_REQUEST_DATA]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set c [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'puts "$a $b $c [request /Common/app-b HTTP_REQUEST]"'
        )
        self.assertEqual(output, "400 400 403 200")

    def test_legacy_blocks_are_not_migrated_or_deleted(self):
        output = self.run_tcl(
            'table set "block:192.0.2.10" 1 600\n'
            'puts "[request /Common/app-a HTTP_REQUEST] '
            '[table lookup -notouch "block:192.0.2.10"]"'
        )
        self.assertEqual(output, "200 1")

    def test_requests_in_same_millisecond_are_all_counted(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'proc clock {args} { return 100000 }\n'
            'set static::max_requests 2\n'
            'puts "[request /Common/app-a HTTP_REQUEST] '
            '[request /Common/app-a HTTP_REQUEST] '
            '[request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 200 429")

    def test_expired_timestamp_counts_are_removed(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'proc clock {args} { return $::now }\n'
            'set ::now 100000\n'
            'set static::max_requests 2\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'set ::now 102001\n'
            'puts "$first $second [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 200 200")

    def test_shared_source_observes_rate_and_rejects_payload(self):
        output = self.run_tcl(
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'set payload [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'set third [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first $second $payload $third '
            '[expr {[string first {WOULD_THROTTLE} $::messages] >= 0}] '
            '[expr {[string first {WOULD_BLOCK} $::messages] >= 0}]"'
        )
        self.assertEqual(output, "200 200 403 200 1 1")

    def test_malformed_exception_enforces_even_for_trusted_source(self):
        output = self.run_tcl(
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data "mode=rate-observe"]\n'
            'set static::trusted_sources_ready 1\n'
            'set static::trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted '
            '[dict create type ip name 192.0.2.0/24 data "owner=TEST"]\n'
            'puts "[request /Common/app-a HTTP_REQUEST] '
            '[request /Common/app-a HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages *SOURCE_POLICY_INVALID*]]"'
        )
        self.assertEqual(output, "200 429 1")

    def test_valid_exception_overrides_trusted_source_bypass(self):
        output = self.run_tcl(
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"]\n'
            'set static::trusted_sources_ready 1\n'
            'set static::trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted '
            '[dict create type ip name 192.0.2.0/24 data "owner=TEST"]\n'
            'puts "[request /Common/app-a HTTP_REQUEST] '
            '[request /Common/app-a HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages *WOULD_THROTTLE*]]"'
        )
        self.assertEqual(output, "200 200 1")

    def test_existing_block_is_honored_when_observe_is_enabled(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'set ::now 100000\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return $::now }\n'
            '    if {$subcommand eq "seconds"} { return [expr {$::now / 1000}] }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set blocked [request /Common/app-a HTTP_REQUEST]\n'
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"]\n'
            'set static::trusted_sources_ready 1\n'
            'set static::trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted '
            '[dict create type ip name 192.0.2.0/24 data "owner=TEST"]\n'
            'set ::now 101000\n'
            'puts "$first $blocked [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 429 429")

    def test_invalid_metadata_and_group_type_do_not_grant_exception(self):
        for group_type, metadata in (
            ("string", "mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"),
            ("ip", "mode=rate-observe;owner=TEST;reason=shared;expires=2099-02-30T00:00:00Z"),
            ("ip", "mode=rate-observe;mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"),
            ("ip", "mode=rate-observe;owner= ;reason=shared;expires=2099-01-01T00:00:00Z"),
        ):
            with self.subTest(group_type=group_type, metadata=metadata):
                output = self.run_tcl(
                    'dict set ::groups /Common/app-a_sources_DG '
                    f'[dict create type {group_type} name 192.0.2.0/24 data {{{metadata}}}]\n'
                    'puts "[request /Common/app-a HTTP_REQUEST] '
                    '[request /Common/app-a HTTP_REQUEST] '
                    '[llength [lsearch -all -inline $::messages *SOURCE_POLICY_INVALID*]]"'
                )
                self.assertEqual(output, "200 429 1")

    def test_exception_removal_takes_effect_after_cache_refresh(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'set ::now 100000\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return $::now }\n'
            '    if {$subcommand eq "seconds"} { return [expr {$::now / 1000}] }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'dict unset ::groups /Common/app-a_sources_DG\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'set ::now 101000\n'
            'puts "$first $second [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 200 429")

    def test_dg_high_injection_rejected_without_observe_block(self):
        output = self.run_tcl(
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"]\n'
            'set static::dg_jailbreak_ready 1\n'
            'set static::dg_name /Common/patterns\n'
            'dict set ::groups /Common/patterns '
            '[dict create type string name synthetic data HIGH]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set payload [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'puts "$first $payload [request /Common/app-a HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages *reason=injection_threshold*]]"'
        )
        self.assertEqual(output, "200 403 200 1")

    def test_cached_exception_expires_before_cache_timeout(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'set ::now 100900\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return $::now }\n'
            '    if {$subcommand eq "seconds"} { return [expr {$::now / 1000}] }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'dict set ::groups /Common/app-a_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=1970-01-01T00:01:41Z"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'set ::now 101000\n'
            'puts "$first $second [request /Common/app-a HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 200 429")


if __name__ == "__main__":
    unittest.main()
