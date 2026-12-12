import { useState } from 'react';
import { confirmAction, notify, TooltipLayer } from '../src/components/Overlays';
import { createRoot } from 'react-dom/client';
import { DataTable } from '../src/components/DataTable';
import '../src/styles.css';

function Trial() {
  const [changes, setChanges] = useState(0);
  return <main className="page-stack" style={{ padding: '2vw' }}><section className="panel">
    <TooltipLayer /><header className="panel-header"><h2>Shared controls · synthetic acceptance fixture</h2></header>
    <label>Fixture name<input defaultValue="Offline interface test" /></label>
    <label><input type="checkbox" aria-label="Enable fixture" />Enable fixture</label>
    <div className="button-row"><button id="confirm-trigger" onClick={async () => { if (await confirmAction('Delete synthetic fixture? No user data is affected.')) setChanges(value => value + 1); }}>Request deletion</button>
      <button id="success-trigger" onClick={() => { notify('Synthetic success', 'success'); notify('Synthetic success', 'success'); }}>Show success</button>
      <button id="warning-trigger" onClick={() => notify('Synthetic warning', 'warning')}>Show warning</button>
      <button id="tooltip-trigger" data-tooltip="Contextual fixture explanation">Tooltip help</button><output id="changes">{changes}</output></div>
    <DataTable label="Fixture records" rows={[{ id: 'a', count: 12 }, { id: 'b', count: 2 }]} rowKey={r => r.id} columns={[{ id: 'id', label: 'ID', value: r => r.id }, { id: 'count', label: 'Count', value: r => r.count }]} />
  </section></main>;
}
createRoot(document.getElementById('root')!).render(<Trial />);
