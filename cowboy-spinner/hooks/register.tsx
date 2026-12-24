import type { Register } from 'claude-code'

import { COLUMNS, ROWS } from './frames'

// One row under the line the engine floats from, so the working line meets
// his middle.
const BOTTOM = -1
// Room for the stars of a petting, where the window has it.
const SKY_COLUMNS = 36
const SKY_ROWS = 12

export const register: Register = on => {
  // How often /pet ran since the mod loaded; the drawing pets him as it grows.
  let pets = 0

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'pet', description: 'Pet the mascot (or click him)', immediate: true })
    return next(e)
  })

  on('command.run', { command: 'pet' }, async $ => {
    pets += 1
    $.ui.invalidate('ui.render')
    return {}
  })

  // One drawing for both states, so a turn starting or ending never moves him
  // or cuts an animation. Fullscreen layout only. He floats: nothing gives him
  // room. The box is wider than he is: arms, hearts, hat and stars need the
  // margin. Its blank cells show the transcript and pass the pointer on.
  on('ui.render', { component: 'BesidePrompt' }, ($, e, next) => {
    const { floatColumns, floatRows } = e.props
    if (e.surface !== 'terminal' || floatColumns < COLUMNS || floatRows < ROWS) return next(e)

    const { Box, Client } = $.ui.resolve(e)
    const columns = Math.min(floatColumns, SKY_COLUMNS)
    const rows = Math.min(floatRows, SKY_ROWS)

    return (
      <Box width={0}>
        <Box position="absolute" anchor="above" bottom={BOTTOM} right={0} width={columns} height={rows}>
          <Client key="mascot" module="./mascot.tsx" props={{ pets, columns, rows }} width={columns} height={rows} />
        </Box>
      </Box>
    )
  })
}
