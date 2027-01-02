#!/usr/bin/env python3
# --------------------------------------------------------------------------
# SCRIPT:   test_irule_vip_isolation.py
# --------------------------------------------------------------------------
# ABSTRACT: Exercise per-VIP iRule state isolation using local Tcl stubs.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED: 261223 BY: Joe Negron - LogicWizards
# UPDATED: 261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - reconcile timer tests
# UPDATED:  261230 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261231.1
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
proc call {name args} { uplevel 1 [linsert $args 0 $name] }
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
proc HTTP::cookie {operation args} {
    if {$operation eq "names"} { return {} }
    error "unsupported cookie operation: $operation"
}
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
proc HTTP::response_header {name} {
    set index [lsearch -exact $::response_args $name]
    if {$index < 0} { return "" }
    return [lindex $::response_args [expr {$index + 1}]]
}
proc HTTP::response_body {} {
    set index [lsearch -exact $::response_args "content"]
    if {$index < 0} { return "" }
    return [lindex $::response_args [expr {$index + 1}]]
}
set ::groups [dict create]
set ::class_searches [dict create]
set ::class_search_id 0
set ::discovery_scans 0
proc class {operation args} {
    if {$operation eq "exists"} {
        return [dict exists $::groups [lindex $args 0]]
    }
    if {$operation eq "type"} {
        return [dict get $::groups [lindex $args 0] type]
    }
    if {$operation eq "size"} {
        return [dict size [dict get $::groups [lindex $args 0] records]]
    }
    if {$operation eq "startsearch"} {
        set group [lindex $args 0]
        set id [incr ::class_search_id]
        dict set ::class_searches $id names [dict keys [dict get $::groups $group records]]
        dict set ::class_searches $id position 0
        incr ::discovery_scans
        return $id
    }
    if {$operation eq "anymore"} {
        set id [lindex $args end]
        return [expr {[dict get $::class_searches $id position] <
            [llength [dict get $::class_searches $id names]]}]
    }
    if {$operation eq "nextelement"} {
        set id [lindex $args end]
        set position [dict get $::class_searches $id position]
        dict set ::class_searches $id position [expr {$position + 1}]
        return [lindex [dict get $::class_searches $id names] $position]
    }
    if {$operation eq "donesearch"} {
        dict unset ::class_searches [lindex $args end]
        return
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
set ::table_timeouts [dict create]
set ::table_lifetimes [dict create]
set ::test_now 0
proc table_expire_if_needed {subtable key} {
    foreach name {::table_timeouts ::table_lifetimes} {
        upvar #0 $name timers
        if {[dict exists $timers $subtable $key] &&
            [dict get $timers $subtable $key] <= $::test_now} {
            dict unset ::entries $subtable $key
            if {[dict exists ::table_timeouts $subtable $key]} {
                dict unset ::table_timeouts $subtable $key
            }
            if {[dict exists ::table_lifetimes $subtable $key]} {
                dict unset ::table_lifetimes $subtable $key
            }
            return
        }
    }
}
proc table {operation args} {
    set subtable ""
    set exclusive 0
    set mustexist 0
    set remaining 0
    set notouch 0
    while {[llength $args] && [string index [lindex $args 0] 0] eq "-"} {
        set option [lindex $args 0]
        set args [lrange $args 1 end]
        switch -- $option {
            -subtable {
                set subtable [lindex $args 0]
                set args [lrange $args 1 end]
            }
            -notouch { set notouch 1 }
            -excl { set exclusive 1 }
            -mustexist { set mustexist 1 }
            -remaining { set remaining 1 }
            default { error "unsupported table option: $option" }
        }
    }
    set key [lindex $args 0]
    if {$operation ne "keys"} {
        table_expire_if_needed $subtable $key
    }
    switch -- $operation {
        keys {
            if {![dict exists $::entries $subtable]} { return {} }
            foreach entry [dict keys [dict get $::entries $subtable]] {
                table_expire_if_needed $subtable $entry
            }
            if {![dict exists $::entries $subtable]} { return {} }
            return [dict keys [dict get $::entries $subtable]]
        }
        lookup {
            if {![dict exists $::entries $subtable $key]} { return "" }
            return [dict get $::entries $subtable $key]
        }
        set -
        add {
            if {$operation eq "add"} {
                if {$exclusive} { error "table add does not accept -excl" }
                set exclusive 1
            }
            if {$exclusive && [dict exists $::entries $subtable $key]} {
                return [dict get $::entries $subtable $key]
            }
            if {$mustexist && ![dict exists $::entries $subtable $key]} {
                return ""
            }
            set value [lindex $args 1]
            dict set ::entries $subtable $key $value
            if {[llength $args] > 2} {
                dict set ::table_timeouts $subtable $key \
                    [expr {$::test_now + [lindex $args 2]}]
            }
            if {[llength $args] > 3} {
                dict set ::table_lifetimes $subtable $key \
                    [expr {$::test_now + [lindex $args 3]}]
            }
            return $value
        }
        delete {
            if {[dict exists $::entries $subtable $key]} {
                dict unset ::entries $subtable $key
            }
            if {[dict exists $::table_timeouts $subtable $key]} {
                dict unset ::table_timeouts $subtable $key
            }
            if {[dict exists $::table_lifetimes $subtable $key]} {
                dict unset ::table_lifetimes $subtable $key
            }
            return
        }
        incr {
            set delta [expr {[llength $args] > 1 ? [lindex $args 1] : 1}]
            if {$mustexist && ![dict exists $::entries $subtable $key]} {
                return ""
            }
            if {![dict exists $::entries $subtable $key]} {
                if {$mustexist} { return "" }
                dict set ::entries $subtable $key 0
                dict set ::table_timeouts $subtable $key [expr {$::test_now + 180}]
            }
            set value [dict get $::entries $subtable $key]
            incr value $delta
            dict set ::entries $subtable $key $value
            if {!$notouch &&
                [dict exists $::table_timeouts $subtable $key]} {
                set remaining [expr {[dict get $::table_timeouts $subtable $key] - $::test_now}]
                dict set ::table_timeouts $subtable $key [expr {$::test_now + $remaining}]
            }
            return $value
        }
        timeout -
        lifetime {
            set timers [expr {$operation eq "timeout" ? "::table_timeouts" : "::table_lifetimes"}]
            upvar #0 $timers timer_table
            if {![dict exists $::entries $subtable $key]} { return "" }
            if {$remaining} {
                if {![dict exists $timer_table $subtable $key]} { return -1 }
                return [expr {[dict get $timer_table $subtable $key] - $::test_now}]
            }
            if {[llength $args] > 1} {
                dict set timer_table $subtable $key [expr {$::test_now + [lindex $args 1]}]
            }
            return
        }
        default { error "unsupported table operation: $operation" }
    }
}
source $::env(SWAGWAF_TEST_RULE)
set static::swagwaf_rc261231_1_max_requests 1
set static::swagwaf_rc261231_1_window_ms 2000
set static::swagwaf_rc261231_1_window_seconds 2
set static::swagwaf_rc261231_1_violation_threshold 1
set static::swagwaf_rc261231_1_violation_window_seconds 30
set static::swagwaf_rc261231_1_block_seconds 600
set static::swagwaf_rc261231_1_trusted_sources_ready 0
set static::swagwaf_rc261231_1_trusted_proxies_ready 0
set static::swagwaf_rc261231_1_trusted_proxies_dg /Common/dg_swagwaf_trusted_proxies
set static::swagwaf_rc261231_1_dg_jailbreak_ready 0
set static::swagwaf_rc261231_1_injection_patterns {"synthetic malicious payload"}
set static::swagwaf_rc261231_1_debug 0
set ::swag_ctx "synthetic"
set ::swag_observe_mode 0
proc request {vip event} {
    set ::vip $vip
    set ::status 200
    set ::response_args {}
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

    def test_rule_init_preserves_other_irules_static_state(self):
        output = self.run_tcl(
            'namespace eval static {set debug 7; set max_requests 723; set dg_name /Common/another_app}\n'
            'uplevel #0 $::events(RULE_INIT)\n'
            'puts [namespace eval static {list $debug $max_requests $dg_name}]\n'
            'puts "[request /Common/canary HTTP_REQUEST] [request /Common/canary HTTP_REQUEST]"'
        )
        self.assertEqual(output.splitlines(), ["7 723 /Common/another_app", "200 200"])

    def test_block_retry_after_reports_remaining_seconds(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return [expr {$::test_now * 1000}] }\n'
            '    if {$subcommand eq "seconds"} { return $::test_now }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'set ::test_now 1000\n'
            'set static::swagwaf_rc261231_1_max_requests 1\n'
            'set static::swagwaf_rc261231_1_violation_threshold 1\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set blocked [request /Common/app-a HTTP_REQUEST]\n'
            'set initial_header [HTTP::response_header "Retry-After"]\n'
            'regexp {"retry_after": ([0-9]+)} [HTTP::response_body] -> initial_body\n'
            'set ::test_now 1590\n'
            'set repeated [request /Common/app-a HTTP_REQUEST]\n'
            'set later_header [HTTP::response_header "Retry-After"]\n'
            'regexp {"retry_after": ([0-9]+)} [HTTP::response_body] -> later_body\n'
            'set ::test_now 1600\n'
            'set expired [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first $blocked $initial_header $initial_body $repeated '
            '$later_header $later_body $expired"'
        )
        self.assertEqual(output, "200 429 600 600 429 10 10 200")

    def test_violation_window_expires_from_first_violation(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return [expr {$::test_now * 1000}] }\n'
            '    if {$subcommand eq "seconds"} { return $::test_now }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'set ::test_now 1000\n'
            'set static::swagwaf_rc261231_1_max_requests 1\n'
            'set static::swagwaf_rc261231_1_violation_threshold 3\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set key "swagwaf:v0.4:viol:$state_scope"\n'
            'set first_count [table lookup -notouch $key]\n'
            'set ::test_now 1025\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set second_count [table lookup -notouch $key]\n'
            'set ::test_now 1031\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set final_count [table lookup -notouch $key]\n'
            'set block_count [llength [lsearch -all -inline $::messages *BLOCKED*]]\n'
            'puts "$first_count $second_count $final_count $block_count"'
        )
        self.assertEqual(output, "1 2 1 0")

    def test_rate_limit_retry_after_reports_time_until_oldest_request_expires(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return [expr {$::test_now * 1000}] }\n'
            '    if {$subcommand eq "seconds"} { return $::test_now }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'set ::test_now 1000\n'
            'set static::swagwaf_rc261231_1_max_requests 1\n'
            'set static::swagwaf_rc261231_1_violation_threshold 3\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set immediate [request /Common/app-a HTTP_REQUEST]\n'
            'set immediate_header [HTTP::response_header "Retry-After"]\n'
            'regexp {"retry_after": ([0-9]+)} [HTTP::response_body] -> immediate_body\n'
            'set ::test_now 1001\n'
            'set later [request /Common/app-a HTTP_REQUEST]\n'
            'set later_header [HTTP::response_header "Retry-After"]\n'
            'regexp {"retry_after": ([0-9]+)} [HTTP::response_body] -> later_body\n'
            'puts "$first $immediate $immediate_header $immediate_body '
            '$later $later_header $later_body"'
        )
        self.assertEqual(output, "200 429 2 2 429 1 1")

    def test_payload_violation_window_is_fixed_from_first_violation(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return [expr {$::test_now * 1000}] }\n'
            '    if {$subcommand eq "seconds"} { return $::test_now }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'set ::test_now 1000\n'
            'set static::swagwaf_rc261231_1_max_requests 100\n'
            'set static::swagwaf_rc261231_1_violation_threshold 7\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set first [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'set ::test_now 1025\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set second [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'set ::test_now 1031\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set third [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'set count [table lookup -notouch "swagwaf:v0.4:viol:$state_scope"]\n'
            'set blocks [llength [lsearch -all -inline $::messages *BLOCKED*]]\n'
            'puts "$first $second $third $count $blocks"'
        )
        self.assertEqual(output, "400 400 400 3 0")

    def test_payload_block_uses_fixed_expiry(self):
        output = self.run_tcl(
            'rename clock original_clock\n'
            'proc clock {subcommand args} {\n'
            '    if {$subcommand eq "clicks"} { return [expr {$::test_now * 1000}] }\n'
            '    if {$subcommand eq "seconds"} { return $::test_now }\n'
            '    return [original_clock $subcommand {*}$args]\n'
            '}\n'
            'set ::test_now 1000\n'
            'set static::swagwaf_rc261231_1_max_requests 100\n'
            'set static::swagwaf_rc261231_1_violation_threshold 1\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set payload [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'set ::test_now 1590\n'
            'set blocked [request /Common/app-a HTTP_REQUEST]\n'
            'set remaining [HTTP::response_header "Retry-After"]\n'
            'set ::test_now 1600\n'
            'set expired [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$payload $blocked $remaining $expired"'
        )
        self.assertEqual(output, "403 429 10 200")
    def test_block_retry_reports_remaining_and_payload_does_not_extend_it(self):
        output = self.run_tcl(
            'request /Common/app-a HTTP_REQUEST\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set ::test_now 100\n'
            'set retry [request /Common/app-a HTTP_REQUEST]\n'
            'regexp {"retry_after": ([0-9]+)} [lindex $::response_args 1] _ body_remaining\n'
            'set header_remaining [lindex $::response_args end]\n'
            'set payload [request /Common/app-a HTTP_REQUEST_DATA]\n'
            'set key "swagwaf:v0.4:block:$state_scope"\n'
            'set after_payload [table timeout -remaining $key]\n'
            'set ::test_now 600\n'
            'puts "$first $retry $body_remaining $header_remaining $payload $after_payload '
            '[table lookup -notouch $key]"'
        )
        self.assertEqual(output, "429 429 500 500 403 500")

    def test_violation_window_starts_at_first_payload_violation(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_max_requests 100\n'
            'set static::swagwaf_rc261231_1_violation_threshold 100\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set results {}\n'
            'foreach mode {0 1} {\n'
            '    set ::test_now 0\n'
            '    set swag_observe_mode $mode\n'
            '    request /Common/app-a HTTP_REQUEST_DATA\n'
            '    set ::test_now 20\n'
            '    request /Common/app-a HTTP_REQUEST_DATA\n'
            '    set prefix [expr {$mode ? "observe-viol" : "viol"}]\n'
            '    set key "swagwaf:v0.4:$prefix:$state_scope"\n'
            '    lappend results [table lookup -notouch $key] [table timeout -remaining $key]\n'
            '    set ::test_now 30\n'
            '    request /Common/app-a HTTP_REQUEST_DATA\n'
            '    lappend results [table lookup -notouch $key] [table timeout -remaining $key]\n'
            '}\n'
            'puts $results'
        )
        self.assertEqual(output, "6 10 3 30 6 10 3 30")

    def test_rate_violation_window_does_not_slide(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_window_ms 60000\n'
            'set static::swagwaf_rc261231_1_violation_threshold 100\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set ::test_now 20\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set key "swagwaf:v0.4:viol:$state_scope"\n'
            'set results [list [table lookup -notouch $key] [table timeout -remaining $key]]\n'
            'set ::test_now 30\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'lappend results [table lookup -notouch $key] [table timeout -remaining $key]\n'
            'puts $results'
        )
        self.assertEqual(output, "2 10 1 30")

    def test_medium_injection_uses_fixed_violation_window(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_max_requests 100\n'
            'set static::swagwaf_rc261231_1_dg_jailbreak_ready 1\n'
            'set static::swagwaf_rc261231_1_dg_name /Common/patterns\n'
            'dict set ::groups /Common/patterns [dict create name synthetic data MEDIUM]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST_DATA\n'
            'set ::test_now 20\n'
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
            'set static::swagwaf_rc261231_1_max_requests 100\n'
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

    def test_expired_violation_does_not_trigger_discovery_or_global_block(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'dict set ::groups /Common/app-b_DG '
            '[dict create type string records [dict create cross_vip_action GLOBAL]]\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'rename table original_table\n'
            'proc table {operation args} {\n'
            '    if {$operation eq "incr" && [lindex $args 1] eq "-mustexist"} {\n'
            '        original_table delete [lindex $args 2]\n'
            '    }\n'
            '    return [original_table $operation {*}$args]\n'
            '}\n'
            'set result [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$result $::discovery_scans '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]] '
            '[table lookup -notouch "swagwaf:v0.4:global-block:192.0.2.10"]"'
        )
        self.assertEqual(output, "503 0 0")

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
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg '
            '[dict create type ip name 192.0.2.11 data {} matches {192.0.2.11}]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'puts "$true_client $identity_source [HTTP::header x-forwarded-for]"'
        )
        self.assertEqual(output, "192.0.2.10 peer 192.0.2.10")

    def test_wrong_proxy_group_type_rejects_with_bounded_diagnostic(self):
        output = self.run_tcl(
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg '
            '[dict create type string records [dict create 192.0.2.10 {}]]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'set a [request /Common/app-a HTTP_REQUEST]\n'
            'set b [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$a $b [llength [lsearch -all -inline $::messages *PROXY_POLICY_INVALID*]]"'
        )
        self.assertEqual(output, "503 503 1")

    def test_proxy_group_lookup_failure_rejects(self):
        output = self.run_tcl(
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg '
            '[dict create type ip name 192.0.2.10 data {}]\n'
            'rename class original_class\n'
            'proc class {operation args} {\n'
            '    if {$operation eq "match" && [lindex $args end] eq $::static::swagwaf_rc261231_1_trusted_proxies_dg} '
            '{ error "synthetic lookup error" }\n'
            '    return [original_class $operation {*}$args]\n'
            '}\n'
            'puts "[request /Common/app-a HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages *PROXY_POLICY_INVALID*]]"'
        )
        self.assertEqual(output, "503 1")

    def test_trusted_proxy_resolves_each_client_and_isolates_rate_state(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_trusted_proxies_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_proxies_dg /Common/proxies\n'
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
            'set static::swagwaf_rc261231_1_violation_threshold 2\n'
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg '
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
            'set static::swagwaf_rc261231_1_max_requests 100\n'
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
            'set static::swagwaf_rc261231_1_trusted_proxies_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_proxies_dg /Common/proxies\n'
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
            'set static::swagwaf_rc261231_1_trusted_sources_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted [dict create type ip name 192.0.2.10 data test matches {192.0.2.10}]\n'
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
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
            'set static::swagwaf_rc261231_1_trusted_sources_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted [dict create type ip name 2001:db8::10 '
            'data test matches {2001:0db8:0:0:0:0:0:10}]\n'
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg '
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
            'set static::swagwaf_rc261231_1_trusted_sources_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted '
            '[dict create type ip name 192.0.2.10 data test]\n'
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg '
            '[dict create type ip name 192.0.2.10 data {}]\n'
            'dict set ::headers x-client-ip [list "203.0.113.20"]\n'
            'set first [request /Common/app-a HTTP_REQUEST]\n'
            'set second [request /Common/app-a HTTP_REQUEST]\n'
            'puts "$first $second [llength [lsearch -all -inline $::messages *CLIENT_ADDRESS_COMPARE_INVALID*]]"'
        )
        self.assertEqual(output, "503 503 1")

    def test_proxy_clients_have_separate_payload_block_state(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_max_requests 100\n'
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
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
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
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
            'dict set ::groups $static::swagwaf_rc261231_1_trusted_proxies_dg [dict create type ip name 192.0.2.10 data {} matches {192.0.2.10}]\n'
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

    def test_canary_marker_is_per_vip_and_replaces_backend_duplicates(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create canary_build_header 1]]\n'
            'dict set ::groups /Common/canary_DG '
            '[dict create type string records [dict create canary_build_header 1]]\n'
            'request /Common/control HTTP_REQUEST\n'
            'set ::headers [dict create]\n'
            'request /Common/control HTTP_RESPONSE\n'
            'set control [HTTP::header count X-SwagWAF-Build]\n'
            'request /Common/canary HTTP_REQUEST\n'
            'set ::headers [dict create x-swagwaf-build [list stale forged]]\n'
            'request /Common/canary HTTP_RESPONSE\n'
            'puts "$control [HTTP::header count X-SwagWAF-Build] '
            '[HTTP::header X-SwagWAF-Build]"'
        )
        self.assertEqual(output, "0 1 v0.4.1-rc.261231.1")

    def test_invalid_canary_marker_setting_rejects_affected_vip(self):
        output = self.run_tcl(
            'dict set ::groups /Common/canary_DG '
            '[dict create type string records [dict create canary_build_header invalid]]\n'
            'puts "[request /Common/canary HTTP_REQUEST] [request /Common/control HTTP_REQUEST]"'
        )
        self.assertEqual(output, "503 200")

    def test_canary_marker_changes_without_waiting_for_settings_cache(self):
        output = self.run_tcl(
            'dict set ::groups /Common/canary_DG '
            '[dict create type string records [dict create '
            'max_requests 100 settings_cache_ms 999999 canary_build_header 1]]\n'
            'request /Common/canary HTTP_REQUEST\n'
            'set ::headers [dict create]\n'
            'request /Common/canary HTTP_RESPONSE\n'
            'set enabled [HTTP::header count X-SwagWAF-Build]\n'
            'dict set ::groups /Common/canary_DG records canary_build_header 0\n'
            'request /Common/canary HTTP_REQUEST\n'
            'set ::headers [dict create]\n'
            'request /Common/canary HTTP_RESPONSE\n'
            'set disabled [HTTP::header count X-SwagWAF-Build]\n'
            'dict set ::groups /Common/canary_DG records canary_build_header invalid\n'
            'set invalid [request /Common/canary HTTP_REQUEST]\n'
            'dict unset ::groups /Common/canary_DG records canary_build_header\n'
            'set removed [request /Common/canary HTTP_REQUEST]\n'
            'set ::headers [dict create]\n'
            'request /Common/canary HTTP_RESPONSE\n'
            'puts "$enabled $disabled $invalid $removed [HTTP::header count X-SwagWAF-Build]"'
        )
        self.assertEqual(output, "1 0 503 200 0")

    def test_cross_vip_preference_inherits_and_rejects_invalid_values(self):
        output = self.run_tcl(
            'request /Common/default HTTP_REQUEST\n'
            'set fallback $cross_vip_action\n'
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create cross_vip_action GLOBAL]]\n'
            'dict set ::groups /Common/local_DG '
            '[dict create type string records [dict create cross_vip_action LOCAL_ONLY]]\n'
            'dict set ::groups /Common/invalid_DG '
            '[dict create type string records [dict create cross_vip_action UNSAFE]]\n'
            'request /Common/global HTTP_REQUEST\n'
            'set inherited $cross_vip_action\n'
            'request /Common/local HTTP_REQUEST\n'
            'set override $cross_vip_action\n'
            'set invalid [request /Common/invalid HTTP_REQUEST]\n'
            'puts "$fallback $inherited $override $invalid '
            '[llength [lsearch -all -inline $::messages *SETTINGS_INVALID*]]"'
        )
        self.assertEqual(output, "WARN_ONLY GLOBAL LOCAL_ONLY 503 1")

    def test_global_blocks_other_vips_only_after_overlap_until_fixed_expiry(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create cross_vip_action GLOBAL]]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set before [request /Common/app-c HTTP_REQUEST]\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set ::test_now 100\n'
            'dict set ::groups /Common/app-d_DG '
            '[dict create type string records [dict create cross_vip_action WARN_ONLY]]\n'
            'set blocked [request /Common/app-d HTTP_REQUEST]\n'
            'set header [HTTP::response_header Retry-After]\n'
            'regexp {"retry_after": ([0-9]+)} [HTTP::response_body] -> body\n'
            'set warning [lindex [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"] 0]\n'
            'set event [lindex [lsearch -all -inline $::messages "*GLOBAL_BLOCKED*"] 0]\n'
            'set ::test_now 600\n'
            'set after [request /Common/app-e HTTP_REQUEST]\n'
            'puts "$before $blocked $header $body $after '
            '[string match {*preference=GLOBAL|action=global_block*} $warning] '
            '[string match {*preference=WARN_ONLY|action=global_block*} $event]"'
        )
        self.assertEqual(output, "200 429 500 500 200 1 1")

    def test_warn_and_local_preferences_do_not_create_global_blocks(self):
        for preference in ("WARN_ONLY", "LOCAL_ONLY"):
            with self.subTest(preference=preference):
                output = self.run_tcl(
                    'dict set ::groups /Common/dg_swagwaf_defaults '
                    '[dict create type string records [dict create cross_vip_action '
                    + preference + ']]\n'
                    'request /Common/app-a HTTP_REQUEST\n'
                    'request /Common/app-a HTTP_REQUEST\n'
                    'request /Common/app-b HTTP_REQUEST\n'
                    'request /Common/app-b HTTP_REQUEST\n'
                    'set warning [lindex [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"] 0]\n'
                    'puts "[request /Common/app-c HTTP_REQUEST] '
                    '[string match {*preference=' + preference + '|action=*} $warning]"'
                )
                self.assertEqual(output, "200 1")

    def test_detecting_vip_override_controls_global_activation(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create cross_vip_action GLOBAL]]\n'
            'dict set ::groups /Common/app-b_DG '
            '[dict create type string records [dict create cross_vip_action WARN_ONLY]]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set before [request /Common/app-c HTTP_REQUEST]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set after [request /Common/app-d HTTP_REQUEST]\n'
            'puts "$before $after"'
        )
        self.assertEqual(output, "200 429")

    def test_global_block_honors_trusted_and_rate_observe_exceptions(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_defaults '
            '[dict create type string records [dict create cross_vip_action GLOBAL]]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set static::swagwaf_rc261231_1_trusted_sources_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_sources_dg /Common/trusted\n'
            'dict set ::groups /Common/trusted '
            '[dict create type ip name 192.0.2.0/24 data "owner=TEST"]\n'
            'set trusted [request /Common/trusted-vip HTTP_REQUEST]\n'
            'dict set ::groups /Common/observe_sources_DG '
            '[dict create type ip name 192.0.2.0/24 data '
            '"mode=rate-observe;owner=TEST;reason=shared;expires=2099-01-01T00:00:00Z"]\n'
            'set observe [request /Common/observe HTTP_REQUEST]\n'
            'set static::swagwaf_rc261231_1_trusted_sources_ready 0\n'
            'set enforced [request /Common/enforced HTTP_REQUEST]\n'
            'puts "$trusted $observe $enforced"'
        )
        self.assertEqual(output, "200 200 429")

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

    def test_overlapping_rate_blocks_warn_with_both_vips_without_unblocking(self):
        output = self.run_tcl(
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set before [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]\n'
            'request /Other/app-b HTTP_REQUEST\n'
            'request /Other/app-b HTTP_REQUEST\n'
            'request /Other/app-b HTTP_REQUEST\n'
            'set warnings [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]\n'
            'set warning [lindex $warnings 0]\n'
            'puts "$before [llength $warnings] '
            '[string match {*true_client=192.0.2.10*} $warning] '
            '[string match {*vip=/Other/app-b*} $warning] '
            '[string match {*WARNING: Potential Target: /Common/app-a*} $warning] '
            '[request /Common/app-a HTTP_REQUEST] [request /Other/app-b HTTP_REQUEST]"'
        )
        self.assertEqual(output, "0 1 1 1 1 429 429")

    def test_cleared_other_block_does_not_warn(self):
        output = self.run_tcl(
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'table delete "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]"\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'puts [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]'
        )
        self.assertEqual(output, "0")

    def test_existing_blocks_are_indexed_on_retries_and_warnings_are_throttled(self):
        output = self.run_tcl(
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-b 192.0.2.10]" 1 600 600\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'set first [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]\n'
            'set ::test_now 60\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'puts "$first [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]"'
        )
        self.assertEqual(output, "1 2")

    def test_untouched_preexisting_block_is_invisible_until_retry(self):
        output = self.run_tcl(
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'set first [request /Common/app-b HTTP_REQUEST]\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'set before [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]\n'
            'set retry [request /Common/app-a HTTP_REQUEST]\n'
            'set after [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]\n'
            'puts "$first $blocked $before $retry $after"'
        )
        self.assertEqual(output, "200 429 0 429 1")

    def test_configured_discovery_finds_untouched_block_without_renewal(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'set first [request /Common/app-b HTTP_REQUEST]\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'set warnings [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]\n'
            'set remaining [table timeout -remaining '
            '"swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]"]\n'
            'puts "$first $blocked [llength $warnings] '
            '[string match {*other_vip=/Common/app-a*action=warn_only*} [lindex $warnings 0]] '
            '$remaining [request /Common/app-c HTTP_REQUEST]"'
        )
        self.assertEqual(output, "200 429 1 1 600 200")

    def test_configured_discovery_activates_global_only_when_selected(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'dict set ::groups /Common/app-b_DG '
            '[dict create type string records [dict create cross_vip_action GLOBAL]]\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$blocked [request /Common/app-c HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*action=global_block*"]]"'
        )
        self.assertEqual(output, "429 429 1")

    def test_expired_peer_block_does_not_trigger_global_after_lookup(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'dict set ::groups /Common/app-b_DG '
            '[dict create type string records [dict create cross_vip_action GLOBAL]]\n'
            'set ::peer_key "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]"\n'
            'table set $::peer_key 1 600 600\n'
            'rename table original_table\n'
            'proc table {operation args} {\n'
            '    set result [original_table $operation {*}$args]\n'
            '    if {$operation eq "lookup" && [lindex $args end] eq $::peer_key && $result eq "1"} {\n'
            '        original_table delete $::peer_key\n'
            '    }\n'
            '    return $result\n'
            '}\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$blocked [request /Common/app-c HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]] '
            '[table timeout -remaining "swagwaf:v0.4:block:[list /Common/app-b 192.0.2.10]"]"'
        )
        self.assertEqual(output, "429 200 0 600")

    def test_configured_discovery_local_only_does_not_block_other_vips(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'dict set ::groups /Common/app-b_DG '
            '[dict create type string records [dict create cross_vip_action LOCAL_ONLY]]\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$blocked [request /Common/app-c HTTP_REQUEST] '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*action=local_block*"]]"'
        )
        self.assertEqual(output, "429 200 1")

    def test_discovery_retry_is_limited_to_once_per_five_seconds(self):
        output = self.run_tcl(
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'set ::test_now 1\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set ::test_now 4\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set early $::discovery_scans\n'
            'set ::test_now 5\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'puts "$early $::discovery_scans '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]] '
            '[table timeout -remaining "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]"] '
            '[table timeout -remaining "swagwaf:v0.4:block:[list /Common/app-b 192.0.2.10]"]"'
        )
        self.assertEqual(output, "0 1 1 595 595")

    def test_new_block_scans_immediately_even_during_retry_interval(self):
        output = self.run_tcl(
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'table delete "swagwaf:v0.4:block:[list /Common/app-b 192.0.2.10]"\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$blocked $::discovery_scans '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]"'
        )
        self.assertEqual(output, "429 1 1")

    def test_invalid_discovery_groups_do_not_scan_partially(self):
        for scenario in (
            'dict create type ip records [dict create /Common/app-a {}]',
            'dict create type string records [dict create /Common/app-a {} invalid {}]',
            'dict create type string records $records',
        ):
            with self.subTest(scenario=scenario):
                output = self.run_tcl(
                    'set records [dict create /Common/app-a {}]\n'
                    'for {set i 0} {$i < 32} {incr i} '
                    '{dict set records /Common/vip-$i {}}\n'
                    'dict set ::groups /Common/dg_swagwaf_block_participants '
                    f'[{scenario}]\n'
                    'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
                    'request /Common/app-b HTTP_REQUEST\n'
                    'set blocked [request /Common/app-b HTTP_REQUEST]\n'
                    'request /Common/app-b HTTP_REQUEST\n'
                    'puts "$blocked [llength [lsearch -all -inline $::messages '
                    '"*DISCOVERY_INCOMPLETE*"]] '
                    '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]"'
                )
                self.assertEqual(output, "429 1 0")

    def test_missing_and_empty_discovery_diagnostics_are_rate_limited(self):
        for setup, reason in (
            ("", "missing"),
            ('dict set ::groups /Common/dg_swagwaf_block_participants '
             '[dict create type string records [dict create]]\n', "empty"),
        ):
            with self.subTest(reason=reason):
                output = self.run_tcl(
                    setup
                    + 'request /Common/app-b HTTP_REQUEST\n'
                    'set blocked [request /Common/app-b HTTP_REQUEST]\n'
                    'set ::test_now 5\n'
                    'request /Common/app-b HTTP_REQUEST\n'
                    'set early [llength [lsearch -all -inline $::messages '
                    '"*DISCOVERY_INCOMPLETE*"]]\n'
                    'set ::test_now 60\n'
                    'request /Common/app-b HTTP_REQUEST\n'
                    'set diagnostics [lsearch -all -inline $::messages "*DISCOVERY_INCOMPLETE*"]\n'
                    f'puts "$blocked $early [llength $diagnostics] '
                    f'[string match *reason={reason}* [lindex $diagnostics 0]]"'
                )
                self.assertEqual(output, "429 1 2 1")

    def test_group_read_failure_preserves_index_and_cleans_up_search(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-c 192.0.2.10]" 1 600 600\n'
            'table set -subtable "swagwaf:v0.4:blocked-vips:192.0.2.10" /Common/app-c 1 600 600\n'
            'rename class original_class\n'
            'set ::next_calls 0\n'
            'proc class {operation args} {\n'
            '    if {$operation eq "nextelement" && [incr ::next_calls] == 2} {error "read failed"}\n'
            '    return [original_class $operation {*}$args]\n'
            '}\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$blocked [dict size $::class_searches] '
            '[llength [lsearch -all -inline $::messages "*DISCOVERY_INCOMPLETE*reason=unreadable*"]] '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*other_vip=/Common/app-a*"]] '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*other_vip=/Common/app-c*"]]"'
        )
        self.assertEqual(output, "429 0 1 0 1")

    def test_discovery_rejects_group_growth_during_enumeration(self):
        output = self.run_tcl(
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records [dict create /Common/app-a {} /Common/app-b {}]]\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'rename class original_class\n'
            'proc class {operation args} {\n'
            '    if {$operation eq "startsearch"} {\n'
            '        for {set i 0} {$i < 31} {incr i} {\n'
            '            dict set ::groups /Common/dg_swagwaf_block_participants records /Common/vip-$i {}\n'
            '        }\n'
            '    }\n'
            '    return [original_class $operation {*}$args]\n'
            '}\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'set blocked [request /Common/app-b HTTP_REQUEST]\n'
            'puts "$blocked [dict size $::class_searches] '
            '[llength [lsearch -all -inline $::messages "*DISCOVERY_INCOMPLETE*reason=oversized*"]] '
            '[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]"'
        )
        self.assertEqual(output, "429 0 1 0")

    def test_discovery_accepts_the_32_vip_boundary(self):
        output = self.run_tcl(
            'set records [dict create /Common/app-a {} /Common/app-b {}]\n'
            'for {set i 0} {$i < 30} {incr i} {dict set records /Common/vip-$i {}}\n'
            'dict set ::groups /Common/dg_swagwaf_block_participants '
            '[dict create type string records $records]\n'
            'table set "swagwaf:v0.4:block:[list /Common/app-a 192.0.2.10]" 1 600 600\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'puts "[llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]] '
            '[llength [lsearch -all -inline $::messages "*DISCOVERY_INCOMPLETE*"]]"'
        )
        self.assertEqual(output, "1 0")

    def test_payload_block_warns_when_another_vip_is_blocked(self):
        output = self.run_tcl(
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST_DATA\n'
            'puts [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]'
        )
        self.assertEqual(output, "1")

    def test_data_group_payload_block_warns_when_another_vip_is_blocked(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_dg_jailbreak_ready 1\n'
            'set static::swagwaf_rc261231_1_dg_name /Common/patterns\n'
            'dict set ::groups /Common/patterns [dict create type string name synthetic data HIGH]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST_DATA\n'
            'puts [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]'
        )
        self.assertEqual(output, "1")

    def test_data_group_deployed_after_rule_init_is_used_per_request(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_dg_jailbreak_ready 0\n'
            'set static::swagwaf_rc261231_1_dg_name /Common/patterns\n'
            'dict set ::groups /Common/patterns [dict create type string name hypothetically data MEDIUM]\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'puts [request /Common/app-a HTTP_REQUEST_DATA]'
        )
        self.assertEqual(output, "400")

    def test_multi_vip_warning_does_not_match_different_clients(self):
        output = self.run_tcl(
            'request /Common/app-a HTTP_REQUEST\n'
            'request /Common/app-a HTTP_REQUEST\n'
            'rename IP::client_addr old_client_addr\n'
            'proc IP::client_addr {} { return "192.0.2.11" }\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'request /Common/app-b HTTP_REQUEST\n'
            'puts [llength [lsearch -all -inline $::messages "*MULTI_VIP_BLOCK_WARNING*"]]'
        )
        self.assertEqual(output, "0")

    def test_injection_violations_are_isolated_between_vips(self):
        output = self.run_tcl(
            'set static::swagwaf_rc261231_1_violation_threshold 5\n'
            'set static::swagwaf_rc261231_1_max_requests 100\n'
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
            'set static::swagwaf_rc261231_1_max_requests 2\n'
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
            'set static::swagwaf_rc261231_1_max_requests 2\n'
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
            'set static::swagwaf_rc261231_1_trusted_sources_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_sources_dg /Common/trusted\n'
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
            'set static::swagwaf_rc261231_1_trusted_sources_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_sources_dg /Common/trusted\n'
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
            'set static::swagwaf_rc261231_1_trusted_sources_ready 1\n'
            'set static::swagwaf_rc261231_1_trusted_sources_dg /Common/trusted\n'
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
            'set static::swagwaf_rc261231_1_dg_jailbreak_ready 1\n'
            'set static::swagwaf_rc261231_1_dg_name /Common/patterns\n'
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
