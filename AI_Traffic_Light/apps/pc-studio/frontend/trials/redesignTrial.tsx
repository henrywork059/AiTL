import { createRoot } from 'react-dom/client';
import { DataTable } from '../src/components/DataTable';
import '../src/styles.css';

function Trial() {
  return <main className="page-stack" style={{ padding: '2vw' }}><section className="panel">
    <header className="panel-header"><h2>Shared controls · synthetic acceptance fixture</h2></header>
    <label>Fixture name<input defaultValue="Offline interface test" /></label>
    <label><input type="checkbox" aria-label="Enable fixture" />Enable fixture</label>
    <DataTable label="Fixture records" rows={[{ id: 'a', count: 12 }, { id: 'b', count: 2 }]} rowKey={r => r.id} columns={[{ id: 'id', label: 'ID', value: r => r.id }, { id: 'count', label: 'Count', value: r => r.count }]} />
  </section></main>;
}
createRoot(document.getElementById('root')!).render(<Trial />);
