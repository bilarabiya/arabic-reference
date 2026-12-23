import data from '../bidi.json' with { type: 'json' };

const ISOLATES = ['LRI', 'RLI', 'FSI'];
const REMOVED = ['LRE', 'RLE', 'LRO', 'RLO', 'PDF', 'BN'];
const NEUTRAL = ['B', 'S', 'WS', 'ON', 'PDI', ...ISOLATES];
const DEEPEST = 125;
const closing = Object.fromEntries(Object.entries(data.brackets).map(([open, close]) => [close, open]));
const side = (k) => (k === 'L' ? 'L' : ['R', 'EN', 'AN'].includes(k) ? 'R' : null);

export function kind(char) {
  const code = char.codePointAt(0);
  let [low, high] = [0, data.classes.length];
  while (high - low > 1) {
    const middle = (low + high) >> 1;
    if (data.classes[middle][0] <= code) low = middle;
    else high = middle;
  }
  return data.classes[low][1];
}

function partners(kinds) {
  const found = new Map();
  const waiting = [];
  kinds.forEach((k, i) => {
    if (ISOLATES.includes(k)) waiting.push(i);
    else if (k === 'PDI' && waiting.length) found.set(waiting.pop(), i);
  });
  return found;
}

function firstStrong(kinds, found, start, end) {
  for (let i = start; i < end; i += 1) {
    if (['L', 'R', 'AL'].includes(kinds[i])) return kinds[i] === 'L' ? 0 : 1;
    if (ISOLATES.includes(kinds[i])) i = (found.get(i) ?? end) - 1;
  }
  return null;
}

function explicit(original, found, base) {
  const levels = original.map(() => base);
  const kinds = [...original];
  const stack = [[base, null, false]];
  let [lostIsolates, lostEmbeddings, openIsolates] = [0, 0, 0];
  original.forEach((given, i) => {
    let k = given;
    const [level, forced] = stack.at(-1);
    if (['LRE', 'RLE', 'LRO', 'RLO', ...ISOLATES].includes(k)) {
      const isolate = ISOLATES.includes(k);
      if (isolate) {
        levels[i] = level;
        kinds[i] = forced ?? k;
      }
      if (k === 'FSI') k = firstStrong(original, found, i + 1, found.get(i) ?? original.length) ? 'RLI' : 'LRI';
      const deeper = level + 1 + ((level % 2 === 1) === (k[0] === 'R') ? 1 : 0);
      if (deeper <= DEEPEST && !lostIsolates && !lostEmbeddings) {
        if (isolate) openIsolates += 1;
        stack.push([deeper, { LRO: 'L', RLO: 'R' }[k] ?? null, isolate]);
      } else if (isolate) lostIsolates += 1;
      else if (!lostIsolates) lostEmbeddings += 1;
    } else if (k === 'PDI') {
      if (lostIsolates) lostIsolates -= 1;
      else if (openIsolates) {
        lostEmbeddings = 0;
        while (!stack.at(-1)[2]) stack.pop();
        stack.pop();
        openIsolates -= 1;
      }
      levels[i] = stack.at(-1)[0];
      kinds[i] = stack.at(-1)[1] ?? k;
    } else if (k === 'PDF') {
      if (lostIsolates) return;
      if (lostEmbeddings) lostEmbeddings -= 1;
      else if (!stack.at(-1)[2] && stack.length > 1) stack.pop();
    } else if (k !== 'BN' && k !== 'B') {
      levels[i] = level;
      kinds[i] = forced ?? k;
    }
  });
  return [levels, kinds];
}

function sequences(kinds, levels, found, base) {
  const kept = kinds.flatMap((k, i) => (REMOVED.includes(k) ? [] : [i]));
  const place = new Map(kept.map((i, at) => [i, at]));
  const runs = [];
  for (const i of kept) {
    if (runs.length && levels[runs.at(-1).at(-1)] === levels[i]) runs.at(-1).push(i);
    else runs.push([i]);
  }
  const starts = new Map(runs.map((run) => [run[0], run]));
  const ends = new Set(found.values());
  return runs.filter((run) => !ends.has(run[0])).map((run) => {
    const joined = [...run];
    while (found.has(joined.at(-1))) joined.push(...starts.get(found.get(joined.at(-1))));
    const level = levels[joined[0]];
    const before = levels[kept[place.get(joined[0]) - 1]] ?? base;
    const last = joined.at(-1);
    const after = ISOLATES.includes(kinds[last]) ? base : levels[kept[place.get(last) + 1]] ?? base;
    return { places: joined, level, start: 'LR'[Math.max(level, before) % 2], end: 'LR'[Math.max(level, after) % 2] };
  });
}

function numbers(ks, start) {
  let before = start;
  ks.forEach((k, i) => {
    if (k === 'NSM') ks[i] = [...ISOLATES, 'PDI'].includes(before) ? 'ON' : before;
    before = ks[i];
  });
  let strong = start;
  ks.forEach((k, i) => {
    if (['L', 'R', 'AL'].includes(k)) strong = k;
    else if (k === 'EN' && strong === 'AL') ks[i] = 'AN';
  });
  ks.forEach((k, i) => { if (k === 'AL') ks[i] = 'R'; });
  for (let i = 1; i < ks.length - 1; i += 1) {
    const near = ks[i - 1];
    if (near === ks[i + 1] && ((ks[i] === 'CS' && ['EN', 'AN'].includes(near)) || (ks[i] === 'ES' && near === 'EN'))) ks[i] = near;
  }
  for (let i = 0; i < ks.length; i += 1) {
    let end = i;
    while (ks[end] === 'ET') end += 1;
    if (end > i && (ks[i - 1] === 'EN' || ks[end] === 'EN')) ks.fill('EN', i, end);
    i = Math.max(end - 1, i);
  }
  ks.forEach((k, i) => { if (['ES', 'ET', 'CS'].includes(k)) ks[i] = 'ON'; });
  strong = start;
  ks.forEach((k, i) => {
    if (k === 'L' || k === 'R') strong = k;
    else if (k === 'EN' && strong === 'L') ks[i] = 'L';
  });
}

function brackets(chars, ks, marks, start, around) {
  const pairs = [];
  const waiting = [];
  for (let i = 0; i < chars.length; i += 1) {
    if (ks[i] !== 'ON') continue;
    const char = chars[i].normalize('NFC');
    if (data.brackets[char]) {
      if (waiting.length === 63) break;
      waiting.push([data.brackets[char].normalize('NFC'), i]);
    } else if (closing[char]) {
      const at = waiting.findLastIndex(([wanted]) => wanted === char);
      if (at >= 0) pairs.push([waiting[at][1], i]);
      if (at >= 0) waiting.length = at;
    }
  }
  for (const [open, close] of pairs.sort((a, b) => a[0] - b[0])) {
    const inside = ks.slice(open + 1, close).map(side).filter(Boolean);
    if (!inside.length) continue;
    const before = ks.slice(0, open).map(side).filter(Boolean).at(-1) ?? start;
    const chosen = inside.includes(around) ? around : before;
    for (let i of [open, close]) {
      ks[i] = chosen;
      while (marks[i + 1]) ks[(i += 1)] = chosen;
    }
  }
}

function neutrals(ks, start, end, around) {
  for (let i = 0; i < ks.length; i += 1) {
    let stop = i;
    while (NEUTRAL.includes(ks[stop])) stop += 1;
    if (stop === i) continue;
    const before = i ? side(ks[i - 1]) : start;
    const after = stop < ks.length ? side(ks[stop]) : end;
    ks.fill(before === after ? before : around, i, stop);
    i = stop - 1;
  }
}

export function levelsOf(text, direction = 'auto') {
  const chars = [...text];
  const original = chars.map(kind);
  const found = partners(original);
  const base = { ltr: 0, rtl: 1 }[direction] ?? firstStrong(original, found, 0, chars.length) ?? 0;
  const [levels, kinds] = explicit(original, found, base);
  for (const { places, level, start, end } of sequences(original, levels, found, base)) {
    const ks = places.map((i) => kinds[i]);
    const around = 'LR'[level % 2];
    numbers(ks, start);
    brackets(places.map((i) => chars[i]), ks, places.map((i) => original[i] === 'NSM'), start, around);
    neutrals(ks, start, end, around);
    places.forEach((i, at) => { levels[i] = level + (level % 2 ? Number(ks[at] !== 'R') : { L: 0, R: 1 }[ks[at]] ?? 2); });
  }
  return { base, levels: levels.map((level, i) => (REMOVED.includes(original[i]) ? null : level)) };
}

export function order(text, given, base) {
  const kinds = [...text].map(kind);
  const levels = [...given];
  let trailing = true;
  for (let i = kinds.length - 1; i >= 0; i -= 1) {
    if (kinds[i] === 'B' || kinds[i] === 'S') {
      levels[i] = base;
      trailing = true;
    } else if (trailing && ['WS', 'PDI', ...ISOLATES].includes(kinds[i])) levels[i] = base;
    else if (levels[i] !== null) trailing = false;
  }
  const places = levels.flatMap((level, i) => (level === null ? [] : [i]));
  for (let limit = Math.max(0, ...places.map((i) => levels[i])); limit > 0; limit -= 1) {
    for (let i = 0; i < places.length; i += 1) {
      let end = i;
      while (end < places.length && levels[places[end]] >= limit) end += 1;
      places.splice(i, end - i, ...places.slice(i, end).reverse());
      i = Math.max(end, i);
    }
  }
  return { places, levels };
}

export function show(text, direction = 'auto') {
  const chars = [...text];
  const { base, levels } = levelsOf(text, direction);
  const { places, levels: final } = order(text, levels, base);
  return places.map((i) => (final[i] % 2 ? data.mirrors[chars[i]] ?? chars[i] : chars[i])).join('');
}
