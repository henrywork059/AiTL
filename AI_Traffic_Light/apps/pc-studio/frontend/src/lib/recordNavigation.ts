/** A retired confirmation cannot consume or commit a newer navigation request. */
export function createRecordNavigationGate() {
  let current: symbol | null = null;
  return {
    begin() {
      const token = Symbol("record-navigation");
      current = token;
      return {
        isCurrent: () => current === token,
        retire: () => { if (current === token) current = null; },
      };
    },
  };
}
