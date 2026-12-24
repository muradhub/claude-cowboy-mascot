import type { Run } from './frames'

// What petting looks like: his own drawings for it, and the stars.

const EYE: Run = ['^', '#000000', 'claude']
const CHEEK: Run = ['▀', '#f59aa8', 'claude']
const MOUTH: Run = ['╰─╯', '#000000', 'claude']
const FEET: Run[] = [['    '], ['▘▘', 'claude'], [' '], ['▝▝', 'claude']]

// Each is as big as a frame of frames.ts.
const CONTENT: Run[][] = [
  [],
  [],
  [['   '], ['▐', 'claude'], EYE, ['███', 'claude'], EYE, ['▌', 'claude']],
  [['  '], ['▝▜', 'claude'], CHEEK, MOUTH, CHEEK, ['▛▘', 'claude']],
  FEET,
]
const SQUASHED: Run[][] = [
  [],
  [],
  [['   '], ['▗▄▄▄▄▄▖', 'claude']],
  [['  '], ['▗▟', 'claude'], EYE, ['███', 'claude'], EYE, ['▙▖', 'claude']],
  FEET,
]
const HOP: Run[][] = [
  [],
  [['  '], ['▝▟', 'claude'], EYE, ['███', 'claude'], EYE, ['▙▘', 'claude']],
  [['   '], ['▐', 'claude'], CHEEK, MOUTH, CHEEK, ['▌', 'claude']],
  FEET,
  [],
]

// Milliseconds into a petting. He purrs until HOP_AT, or as long as he is held.
export const HOP_AT = 1000
export const BURST_AT = HOP_AT + 150
const LAND_AT = BURST_AT + 350
export const DONE_AT = LAND_AT + 900

export function petArt(time: number): Run[][] {
  if (time < HOP_AT) return time % 250 < 100 ? SQUASHED : CONTENT
  if (time < BURST_AT) return SQUASHED
  if (time < LAND_AT) return HOP
  return time < LAND_AT + 100 ? SQUASHED : CONTENT
}

export type Spark = {
  x: number
  y: number
  vx: number
  vy: number
  age: number
  life: number
  glyphs: string
  colors: readonly string[]
}

// Every glyph is one cell wide. Both lists go from newborn to gone.
const STAR = '✦✦✧+·'
const HEART = '♥♥♥♥·'
const GOLD = ['#fff3c4', '#ffd75f', '#ffd75f', '#d7a13b', '#7a5c2a']
const ORANGE = ['#ffe0d0', '#f0956f', '#d77757', '#a85a40', '#6b4430']
const BLUE = ['#e4f4ff', '#8fd0ff', '#8fd0ff', '#5b8fc0', '#3d5870']
const PINK = ['#ffd0da', '#ff7a98', '#e0486a', '#b03a56', '#6b2c3c']

// A cell is about twice as tall as wide, so sideways speed is doubled.
export function burst(x: number, y: number, count: number, power: number): Spark[] {
  return Array.from({ length: count }, (_, i) => {
    // A fan from just below level on one side, over the top, to the other.
    const angle = Math.PI * (-0.1 + (1.2 * (i + Math.random())) / count)
    const speed = power * (0.4 + 0.6 * Math.random())
    const isHeart = Math.random() < 0.2
    const colors = [GOLD, GOLD, ORANGE, BLUE][Math.floor(Math.random() * 4)] ?? GOLD
    return {
      x,
      y,
      vx: Math.cos(angle) * speed * 2,
      vy: -Math.sin(angle) * speed,
      age: 0,
      life: 14 + Math.floor(Math.random() * 14),
      glyphs: isHeart ? HEART : STAR,
      colors: isHeart ? PINK : colors,
    }
  })
}

// One tick of flight: slowed by the air, then pulled down.
export function fly(sparks: Spark[]): Spark[] {
  return sparks
    .map(s => ({ ...s, x: s.x + s.vx, y: s.y + s.vy, vx: s.vx * 0.92, vy: s.vy * 0.92 + 0.012, age: s.age + 1 }))
    .filter(s => s.age < s.life)
}

// Him at the bottom right of the region, the sparks behind him, as runs.
export function compose(art: Run[][], sparks: Spark[], columns: number, rows: number, artColumns: number): Run[][] {
  const grid: (Run | undefined)[][] = Array.from({ length: rows }, () => Array(columns).fill(undefined))

  for (const s of sparks) {
    const row = grid[Math.round(s.y)]
    const x = Math.round(s.x)
    if (!row || x < 0 || x >= columns) continue
    const stage = Math.floor((s.age / s.life) * 5)
    row[x] = [[...s.glyphs][stage] ?? '·', s.colors[stage]]
  }
  art.forEach((runs, y) => {
    const row = grid[rows - art.length + y]
    let x = columns - artColumns
    for (const [text, color, background] of runs) {
      for (const char of text) {
        if (row && color) row[x] = [char, color, background]
        x += 1
      }
    }
  })

  return grid.map(cells => {
    const runs: Run[] = []
    for (const [text, color, background] of cells.map((cell): Run => cell ?? [' '])) {
      const last = runs[runs.length - 1]
      if (last && last[1] === color && last[2] === background) last[0] += text
      else runs.push([text, color, background])
    }
    if (runs.length > 0 && !runs[runs.length - 1]?.[1]) runs.pop()
    return runs
  })
}
