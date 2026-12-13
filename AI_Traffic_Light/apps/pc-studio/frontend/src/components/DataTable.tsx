import { useMemo, useState, type ReactNode } from "react";

export type Column<T> = { id: string; label: string; value: (row: T) => string | number; render?: (row: T) => ReactNode };

/** Sort a copy, retain domain row identity, and leave the caller's data untouched. */
export function DataTable<T>({ rows, columns, rowKey, label }: { rows: T[]; columns: Column<T>[]; rowKey: (row: T) => string; label: string }) {
  const [sort, setSort] = useState<{ id: string; descending: boolean } | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const ordered = useMemo(() => {
    const column = columns.find(item => item.id === sort?.id);
    if (!column || !sort) return rows;
    return [...rows].sort((a, b) => {
      const x = column.value(a), y = column.value(b);
      const result = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y), undefined, { numeric: true });
      return sort.descending ? -result : result;
    });
  }, [rows, columns, sort]);
  return <div className="table-wrapper" role="region" aria-label={label} tabIndex={0}><table>
    <caption className="visually-hidden">{label}. Activate a column to sort; activate a row to select it.</caption>
    <thead><tr>{columns.map(column => <th key={column.id} scope="col" aria-sort={sort?.id === column.id ? sort.descending ? "descending" : "ascending" : "none"}>
      <button type="button" className="table-sort" onClick={() => setSort({ id: column.id, descending: sort?.id === column.id && !sort.descending })}>{column.label}<span aria-hidden="true"> {sort?.id === column.id ? sort.descending ? "↓" : "↑" : "↕"}</span></button>
    </th>)}</tr></thead>
    <tbody>{ordered.map(row => <tr key={rowKey(row)} className={selected === rowKey(row) ? "is-selected" : undefined} tabIndex={0} aria-label={`Select ${rowKey(row)}`} onClick={() => setSelected(rowKey(row))} onKeyDown={event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); setSelected(rowKey(row)); } }}>
      {columns.map(column => <td key={column.id}>{column.render ? column.render(row) : column.value(row)}</td>)}
    </tr>)}</tbody>
  </table>{rows.length === 0 && <p className="small-note">No records available.</p>}</div>;
}
