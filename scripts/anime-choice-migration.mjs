/**
 * Pure compatibility layer. Never changes localStorage. The caller must keep
 * the legacy key intact and only persist the new result after explicit release approval.
 */
export function migrateAnimeChoices(legacy, existing, records) {
  const valid = value => value !== null && typeof value === 'object' && !Array.isArray(value);
  if (!valid(legacy) || !valid(existing) || !Array.isArray(records)) throw new TypeError('Invalid migration input');
  const byLegacy = new Map(), byId = new Map();
  for (const r of records) {
    if (!/^anime:Q[1-9]\d*$/.test(r.id) || !Number.isInteger(r.year) || r.year < 1963 || r.year > 2026 || byId.has(r.id)) throw new Error('Invalid canonical ID or year');
    byId.set(r.id,r);
    if (r.legacyId) {
      if (byLegacy.has(r.legacyId)) throw new Error('Duplicate legacy alias');
      byLegacy.set(r.legacyId,r);
    }
  }
  const choices = Object.create(null), unresolved = [], conflicts = [];
  for (const [year,id] of Object.entries(existing)) {
    if (!/^\d{4}$/.test(year) || typeof id !== 'string' || byId.get(id)?.year !== Number(year)) {
      unresolved.push({year,id,source:'existing'});continue;
    }
    choices[year]=id;
  }
  for (const [year,id] of Object.entries(legacy)) {
    const r=byLegacy.get(id) || byId.get(id);
    if (!/^\d{4}$/.test(year) || !r || r.year!==Number(year)) {
      unresolved.push({year,id,source:'legacy'});continue;
    }
    if (choices[year] && choices[year]!==r.id) {
      conflicts.push({year,kept:choices[year],legacy:r.id});continue;
    }
    choices[year]=r.id;
  }
  return {choices,unresolved,conflicts,canPersist:unresolved.length===0&&conflicts.length===0};
}
