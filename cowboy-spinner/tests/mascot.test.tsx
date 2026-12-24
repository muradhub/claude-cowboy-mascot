import { expect, test } from 'claude-code/testing'

import { ANIMATIONS, COLUMNS, FRAMES, ROWS } from '../hooks/frames'

const CELL = {
  plugin: 'cowboy-spinner',
  surface: 'terminal',
  component: 'BesidePrompt',
  requestId: 'cell',
  viewport: { columns: 110, rows: 40 },
} as const
const props = { maxColumns: 40, floatRows: 20, floatColumns: 40, isWorking: false, view: {} }

for (const isWorking of [false, true]) {
  test(`he is drawn while isWorking is ${isWorking}`, async $ => {
    const ui = await $.ui.mount({ ...CELL, props: { ...props, isWorking } })
    expect(await ui.find({ type: 'Client' })).toBeDefined()
    await ui.unmount()
  })
}

test('with no room he is left out', async $ => {
  const ui = await $.ui.mount({ ...CELL, props: { ...props, floatColumns: 5 } })
  expect(await ui.find({ type: 'Client' })).toBeUndefined()
  await ui.unmount()
})

test('every animation names frames that exist and fit his box', async () => {
  expect(ANIMATIONS.length).toBe(12)
  for (const [, steps] of ANIMATIONS) for (const [frame] of steps) expect(FRAMES[frame]).toBeDefined()
  for (const frame of FRAMES) {
    expect(frame.length).toBe(ROWS)
    for (const row of frame) expect(row.map(run => run[0]).join('').length <= COLUMNS).toBe(true)
  }
})

// He stands at the bottom right of a 36 x 12 region: his head is at 29, 9.
const HEAD = { x: 29, y: 9 } as const
const drawn = async (ui: { drawn: (scope: { in: string }) => Promise<unknown> }) =>
  JSON.stringify(await ui.drawn({ in: 'mascot' }))
const stars = (text: string) => (text.match(/[✦✧♥+·]/g) ?? []).length

test('a click on him makes him purr, hop and throw stars, then rest', async $ => {
  const ui = await $.ui.mount({ ...CELL, props })
  const before = await drawn(ui)
  await ui.pointer({ type: 'down', ...HEAD, button: 'left' })
  await ui.pointer({ type: 'up', ...HEAD, button: 'left' })
  await ui.advance(200)
  expect(await drawn(ui)).toContain('^')
  await ui.advance(1200)
  expect(stars(await drawn(ui)) > 8).toBe(true)
  await ui.advance(4000)
  expect(await drawn(ui)).toBe(before)
  await ui.unmount()
})

test('a click beside him is no pet', async $ => {
  const ui = await $.ui.mount({ ...CELL, props })
  const before = await drawn(ui)
  await ui.pointer({ type: 'down', x: 5, y: 3, button: 'left' })
  await ui.advance(300)
  expect(await drawn(ui)).toBe(before)
  await ui.unmount()
})

test('held he keeps purring, and hops once let go', async $ => {
  const ui = await $.ui.mount({ ...CELL, props })
  await ui.pointer({ type: 'down', ...HEAD, button: 'left' })
  await ui.advance(4000)
  expect(stars(await drawn(ui)) < 12).toBe(true)
  await ui.pointer({ type: 'up', ...HEAD, button: 'left' })
  await ui.advance(6000)
  expect(await drawn(ui)).not.toContain('^')
  await ui.unmount()
})

test('with reduced motion he smiles and throws nothing', async $ => {
  const ui = await $.ui.mount({ ...CELL, props })
  await ui.setMotionReduced(true)
  await ui.pointer({ type: 'down', ...HEAD, button: 'left' })
  await ui.pointer({ type: 'up', ...HEAD, button: 'left' })
  await ui.advance(1300)
  const text = await drawn(ui)
  expect(text).toContain('^')
  expect(stars(text)).toBe(0)
  await ui.unmount()
})

test('/pet pets him', async $ => {
  const ui = await $.ui.mount({ ...CELL, props })
  await $.command.run({
    command: 'pet',
    args: '',
    origin: { kind: 'composer' },
    presentation: { isFullscreen: true, columns: 110 },
  })
  await ui.advance(200)
  expect(await drawn(ui)).toContain('^')
  await ui.unmount()
})
