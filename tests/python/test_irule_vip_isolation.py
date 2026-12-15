#!/usr/bin/env python3
# --------------------------------------------------------------------------
# SCRIPT:   test_irule_vip_isolation.py
# --------------------------------------------------------------------------
# ABSTRACT: Exercise per-VIP iRule state isolation using local Tcl stubs.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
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
    if {$operation ne "equals" || $address ne $other ||
        ![regexp {^[0-9a-fA-F:.]+$} $address]} {
        error "invalid synthetic IP address"
    }
    return 1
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
proc HTTP::respond {status args} { set ::status $status }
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
    set name [dict get $::groups $group name]
    set data [dict get $::groups $group data]
    switch -- $option {
        -name { return $name }
        -value { return $data }
        -element { return [list $name $data] }
        default { error "unsupported class match option: $option" }
    }
}
set ::entries [dict create]
proc table {operation args} {
    set subtable ""
    while {[llength $args] && [string index [lindex $args 0] 0] eq "-"} {
        set option [lindex $args 0]
        set args [lrange $args 1 end]
        switch -- $option {
            -subtable {
                set subtable [lindex $args 0]
                set args [lrange $args 1 end]
            }
            -notouch {}
            default { error "unsupported table option: $option" }
        }
    }
    set key [lindex $args 0]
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
            return $value
        }
        delete {
            if {[dict exists $::entries $subtable $key]} {
                dict unset ::entries $subtable $key
            }
            return
        }
        incr {
            set delta [expr {[llength $args] > 1 ? [lindex $args 1] : 1}]
            if {![dict exists $::entries $subtable $key]} {
                dict set ::entries $subtable $key 0
            }
            set value [dict get $::entries $subtable $key]
            incr value $delta
            dict set ::entries $subtable $key $value
            return $value
        }
        timeout { return }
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

    def test_forwarded_xff_client_is_logged_and_sent_to_backend(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for '
            '[list "203.0.113.20, 198.51.100.40"]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header x-forwarded-for] '
            '[HTTP::header X-Custom-XFF] '
            '[expr {[string first {|true_client=203.0.113.20|xff=203.0.113.20|} $::swag_ctx] >= 0}] '
            '[expr {[string first {|identity_source=xff|identity_trust=unverified|} $::swag_ctx] >= 0}]"'
        )
        self.assertEqual(output, "200 203.0.113.20 203.0.113.20 1 1")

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
        self.assertEqual(output, "200 1 2001:db8::20 1 2001:db8::20 1")

    def test_invalid_forwarded_value_falls_back_with_diagnostic(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for [list "not-an-ip"]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header x-forwarded-for] '
            '[expr {[string first {|true_client=192.0.2.10|xff=192.0.2.10|} $::swag_ctx] >= 0}] '
            '[llength [lsearch -all -inline $::messages *INVALID_CLIENT_IP*]]"'
        )
        self.assertEqual(output, "200 192.0.2.10 1 1")

    def test_malformed_header_value_does_not_break_request(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for [list [format %c 123]]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status [HTTP::header x-forwarded-for] '
            '[llength [lsearch -all -inline $::messages *INVALID_CLIENT_IP*]]"'
        )
        self.assertEqual(output, "200 192.0.2.10 1")

    def test_client_identity_event_is_emitted_for_clean_request(self):
        output = self.run_tcl(
            'dict set ::headers x-forwarded-for [list "203.0.113.20"]\n'
            'set status [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$status '
            '[llength [lsearch -all -inline $::messages *CLIENT_IDENTITY*true_client=203.0.113.20*xff=203.0.113.20*]]"'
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
            'puts "[request /Common/app-a HTTP_REQUEST_DATA] '
            '[request /Common/app-b HTTP_REQUEST]"'
        )
        self.assertEqual(output, "403 200")

    def test_injection_violations_are_isolated_between_vips(self):
        output = self.run_tcl(
            'set static::violation_threshold 5\n'
            'puts "[request /Common/app-a HTTP_REQUEST_DATA] '
            '[request /Common/app-b HTTP_REQUEST_DATA] '
            '[request /Common/app-a HTTP_REQUEST_DATA] '
            '[request /Common/app-b HTTP_REQUEST]"'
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
