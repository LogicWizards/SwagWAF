#!/usr/bin/env python3
# --------------------------------------------------------------------------
# SCRIPT:   test_irule_vip_isolation.py
# --------------------------------------------------------------------------
# ABSTRACT: Exercise per-VIP iRule state isolation using local Tcl stubs.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.1.0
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
proc log {args} {}
proc virtual {arg} { return $::vip }
proc IP::client_addr {} { return "192.0.2.10" }
proc IP::local_addr {} { return "192.0.2.20" }
proc IP::remote_addr {} { return "192.0.2.10" }
proc TCP::client_port {} { return 12345 }
proc TCP::local_port {} { return 443 }
proc HTTP::method {} { return "GET" }
proc HTTP::uri {} { return "/" }
proc HTTP::payload {} { return "synthetic malicious payload" }
proc HTTP::header {args} { return "" }
proc HTTP::respond {status args} { set ::status $status }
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


if __name__ == "__main__":
    unittest.main()
