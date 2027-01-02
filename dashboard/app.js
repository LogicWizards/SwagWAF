// --------------------------------------------------------------------------
// SCRIPT:   dashboard/app.js
// --------------------------------------------------------------------------
// ABSTRACT: Local SwagWAF policy editor and plan preview; no device access.
// CREATED:  261228 BY: Joe Negron - LogicWizards
// UPDATED:  261231 BY: Joe Negron - LogicWizards - candidate rc.261231.1
// AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
// VERSION:  0.4.1-rc.261231.1
// ARCHITECT: JN
// TECHLEAD: JN
// --------------------------------------------------------------------------
const scopeSelect = document.getElementById('policy-scope');
const dataGroupSelect = document.getElementById('data-group-name');
const globalEditor = document.getElementById('global-editor');
const vipEditor = document.getElementById('vip-editor');
const configPreview = document.getElementById('config-preview');
const output = document.getElementById('terminal-output');
const planOutput = document.getElementById('plan-output');
const vipTarget = document.getElementById('vip-target');
const vipMode = document.getElementById('vip-mode');
const globalGroup = '/Common/dg_swagwaf_defaults';
const candidate = {
  revision: 'v0.4.1-rc.261231.1',
  source_sha256: '6fd53a692c6c3cf4b025639597de9fa5b44d5fa92427accfb4a98e127f3e7df7',
  identity_status: 'Local candidate reference only; not deployed-source verification',
};

function policyFields() {
  const prefix = scopeSelect.value === 'vip' ? 'vip' : 'global';
  return [
    ['max_requests', `${prefix}-rate-limit`],
    ['window_ms', `${prefix}-window`],
    ['block_seconds', `${prefix}-block`],
  ];
}

function getPolicyValues() {
  if (scopeSelect.value === 'vip' && vipMode.value === 'inherit') return [];
  return policyFields()
    .map(([key, id]) => [key, document.getElementById(id).value.trim()])
    .filter(([, value]) => value !== '');
}

function selectedGroup() {
  return scopeSelect.value === 'vip' ? `${vipTarget.value}_DG` : globalGroup;
}

function invalidatePlan() {
  planOutput.textContent = 'Preview invalidated. Submit a new simulation or download a freshly validated sample plan.';
  output.textContent = '# SIMULATION ONLY - selections changed; previous output is no longer current.\n# No command was executed.';
}

function updatePreview() {
  const isVip = scopeSelect.value === 'vip';
  const inherit = isVip && vipMode.value === 'inherit';
  policyFields().forEach(([, id]) => { document.getElementById(id).disabled = inherit; });
  configPreview.textContent = [
    `Data group: ${selectedGroup()}`,
    `Scope: ${isVip ? `${vipTarget.value}; ${vipMode.value}` : 'Shared global defaults'}`,
    'Pending sample records:',
    ...getPolicyValues().map(([key, value]) => `${key} = ${value}`),
    inherit ? 'No VIP records proposed; existing overrides are NOT removed.' : 'Blank values omitted; no deletion proposed.',
    'No values are saved or read from a device.',
  ].join('\n');
  invalidatePlan();
}

function updateScope() {
  const isVip = scopeSelect.value === 'vip';
  globalEditor.hidden = isVip;
  vipEditor.hidden = !isVip;
  dataGroupSelect.value = isVip ? 'vip-settings' : globalGroup;
  document.querySelector(`input[name="artifact"][value="${globalGroup}"]`).checked = !isVip;
  document.querySelector('input[name="artifact"][value="vip-settings"]').checked = isVip;
  updatePreview();
}

function buildPlan() {
  const targets = [...document.querySelectorAll('input[name="target"]:checked')].map((input) => input.value);
  const selectedArtifacts = [...document.querySelectorAll('input[name="artifact"]:checked')].map((input) => input.value);
  const groupSelected = selectedArtifacts.includes(scopeSelect.value === 'vip' ? 'vip-settings' : globalGroup);
  if (!targets.length || !selectedArtifacts.length) {
    output.textContent = '# BLOCKED - select at least one sample LTM and one artifact.\n# No command was executed.';
    planOutput.textContent = 'No valid plan: target or artifact selection is empty.';
    return null;
  }
  if (groupSelected) {
    for (const [, id] of policyFields()) {
      const field = document.getElementById(id);
      if (!field.disabled && (!field.checkValidity() || (field.value && !/^[1-9][0-9]*$/.test(field.value)))) {
        field.focus();
        output.textContent = `# BLOCKED - ${id} must be a positive whole number within its displayed limits.\n# No command was executed.`;
        planOutput.textContent = 'No valid plan: correct the policy value.';
        return null;
      }
    }
  }
  const plan = {
    schema_version: 1,
    simulation_only: true,
    executable: false,
    candidate,
    targets,
    artifacts: selectedArtifacts.map((artifact) => artifact === 'vip-settings' ? `${vipTarget.value}_DG` : artifact),
    policy: {
      scope: scopeSelect.value,
      virtual_server: scopeSelect.value === 'vip' ? vipTarget.value : null,
      data_group: selectedGroup(),
      mode: scopeSelect.value === 'vip' ? vipMode.value : 'global',
      proposed_records: groupSelected ? Object.fromEntries(getPolicyValues()) : {},
      deletion_requested: false,
      cross_vip_action: 'WARN_ONLY',
    },
    change_reference: document.getElementById('change-reference').value.trim(),
    operator_note: document.getElementById('change-reason').value.trim(),
    required_live_gates: ['Approved device scope', 'Authoritative source and ordered attachment readback',
      'Protected recovery snapshot', 'HA and control health', 'Reviewed exact diff and explicit apply approval'],
  };
  planOutput.textContent = JSON.stringify(plan, null, 2);
  return plan;
}

function simulate(plan) {
  output.textContent = [
    '# SIMULATION ONLY - no command has been executed.',
    `# Candidate reference: ${plan.candidate.revision}; NOT verified on a device`,
    `# Change reference: ${plan.change_reference || '(not supplied)'}`,
    `# Operator note: ${plan.operator_note || '(not supplied)'}`,
    `# Editing scope: ${plan.policy.data_group}; mode: ${plan.policy.mode}`,
    ...Object.entries(plan.policy.proposed_records).map(([key, value]) => `# ${key} = ${value}`),
    '',
    ...plan.targets.flatMap((target) => [
      `$ ssh -i [private-key placeholder; not loaded] operator@${target}`,
      '[SIMULATION] An approved SSH key/certificate identity would be selected; no credential is loaded.',
      '[SIMULATION] Would read source, ordered attachments, records and recovery data before computing a diff.',
      ...plan.artifacts.map((artifact) => `[SIMULATION] Selected artifact: ${artifact}`),
      '[SIMULATION] Would preserve unrelated records and attachment order; never auto-sync HA.',
      '[BLOCKED FOR LIVE USE] Explicit approval and required live gates are missing.',
      '$ exit',
      '',
    ]),
    '[SIMULATION COMPLETE] No network, certificate, SSH, REST, upload or TMSH operation occurred.',
  ].join('\n');
}

scopeSelect.addEventListener('change', updateScope);
dataGroupSelect.addEventListener('change', () => {
  scopeSelect.value = dataGroupSelect.value === 'vip-settings' ? 'vip' : 'global';
  updateScope();
});
document.querySelectorAll('.policy-value, #vip-target, #vip-mode').forEach((control) => {
  control.addEventListener('input', updatePreview);
  control.addEventListener('change', updatePreview);
});
document.querySelectorAll('input[name="target"], input[name="artifact"], #change-reference, #change-reason').forEach((control) => {
  control.addEventListener('input', invalidatePlan);
  control.addEventListener('change', invalidatePlan);
});
document.getElementById('simulate-push').addEventListener('click', () => {
  const plan = buildPlan();
  if (plan) simulate(plan);
});
document.getElementById('export-plan').addEventListener('click', () => {
  const plan = buildPlan();
  if (!plan) return;
  simulate(plan);
  const url = URL.createObjectURL(new Blob([JSON.stringify(plan, null, 2)], { type: 'application/json' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'swagwaf-sample-plan.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
updateScope();
