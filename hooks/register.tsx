import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Action } from '../types'

const action = atom({ plugin: 'mascot-everywhere', key: 'action' } as const, 'none' as Action)
const until = atom({ plugin: 'mascot-everywhere', key: 'until' } as const, 0)
const tick = atom({ plugin: 'mascot-everywhere', key: 'tick' } as const, 0)
const lastActive = atom({ plugin: 'mascot-everywhere', key: 'lastActive' } as const, 0)
const clicks = atom({ plugin: 'mascot-everywhere', key: 'clicks' } as const, 0)
const isHidden = atom({ plugin: 'mascot-everywhere', key: 'isHidden' } as const, false)

const ORANGE = '#e8845a'
const TICK_MS = 400
const SLEEP_AFTER = 300 // ticks of inactivity (~2 min)
const PICKS: Action[] = ['wave', 'dance', 'jump', 'spin', 'happy']
const SAYS: Record<string, string> = {
  wave: 'Salut, Dragoș!',
  dance: '♪ ♫ ♪',
  jump: 'Hop!',
  spin: 'Ameț… 🌀',
  happy: 'Ești grozav!',
  sleep: 'z Z z',
  work: 'Lucrez cu tine…',
}
const BLANK = ' '.repeat(7)

type Pose = { eyes: string; lUp: boolean; rUp: boolean; apart: boolean; hop: boolean }

const draw = (p: Pose): string[] => {
  const top = `${p.lUp ? '╲' : ' '}▄███▄${p.rUp ? '╱' : ' '}`
  const face = `${p.lUp ? ' ' : '▐'}█${p.eyes}█${p.rUp ? ' ' : '▌'}`
  const body = ' ▀███▀ '
  const legs = p.apart ? '█▀   ▀█' : ' █▀ ▀█ '
  return p.hop ? [top, face, body, legs, BLANK] : [BLANK, top, face, body, legs]
}

const pose = (a: Action, working: boolean, t: number): Pose => {
  const base: Pose = { eyes: '■ ■', lUp: false, rUp: false, apart: false, hop: false }
  const odd = t % 2 === 1
  if (working) return { ...base, eyes: odd ? '■ ■' : '▪ ▪', lUp: odd, rUp: !odd }
  switch (a) {
    case 'wave':
      return { ...base, eyes: '▀ ▀', rUp: odd }
    case 'dance':
      return { ...base, eyes: '▀ ▀', lUp: odd, rUp: !odd, apart: odd, hop: t % 4 < 2 }
    case 'jump':
      return { ...base, eyes: '■ ■', lUp: t % 4 < 2, rUp: t % 4 < 2, hop: t % 4 < 2 }
    case 'spin':
      return { ...base, eyes: ['■  ', ' ■ ', '  ■', ' ■ '][t % 4] ?? '■ ■' }
    case 'happy':
      return { ...base, eyes: '^ ^', lUp: true, rUp: true, hop: odd }
    case 'sleep':
      return { ...base, eyes: '‾ ‾' }
    default: {
      const look = t % 17
      const eyes = t % 9 === 0 ? '‾ ‾' : look === 4 || look === 5 ? '■  ' : look === 11 || look === 12 ? '  ■' : '■ ■'
      return { ...base, eyes, apart: t % 23 === 7 }
    }
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'mascot', description: 'Arată/ascunde mascota' })
    $.clock.every(TICK_MS, async () => {
      const t = await update($, tick, n => n + 1)
      const a = await read($, action)
      if (a !== 'none' && a !== 'sleep' && t >= (await read($, until))) {
        await update($, action, () => 'none')
      } else if (a === 'none' && t - (await read($, lastActive)) > SLEEP_AFTER) {
        await update($, action, () => 'sleep')
      }
    })
    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    await update($, lastActive, () => 0)
    const t = await read($, tick)
    await update($, lastActive, () => t)
    await update($, action, () => 'none')
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    const t = await read($, tick)
    await update($, action, () => 'happy')
    await update($, until, () => t + 6)
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey || (await read($, isHidden))) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    const t = await read($, tick)
    const a = await read($, action)
    const working = e.props.isWorking
    const say = working ? SAYS.work : SAYS[a] ?? ''

    return (
      <Box gap="sm">
        <Button
          key="mascot"
          plain
          label="Mascotă"
          onPress={async () => {
            const n = await update($, clicks, c => c + 1)
            const now = await read($, tick)
            await update($, lastActive, () => now)
            await update($, action, () => PICKS[(n + now) % PICKS.length])
            await update($, until, () => now + 10)
          }}
        >
          <Box mono flexDirection="column">
            {draw(pose(a, working, t)).map(line => (
              <Text color={ORANGE}>{line}</Text>
            ))}
          </Box>
        </Button>
        {say !== '' && <Text dimColor>{say}</Text>}
        <Button key="hide" label="Ascunde" onPress={() => update($, isHidden, () => true)} />
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: 'mascot' }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const t = await read($, tick)
    const a = await read($, action)
    const n = await read($, clicks)
    const say = SAYS[a] ?? 'Dă click pe mine!'

    return (
      <Box flexDirection="column" gap="sm">
        <Button
          key="mascot-pane"
          plain
          label="Mascotă"
          onPress={async () => {
            const c = await update($, clicks, x => x + 1)
            const now = await read($, tick)
            await update($, lastActive, () => now)
            await update($, action, () => PICKS[(c + now) % PICKS.length])
            await update($, until, () => now + 10)
          }}
        >
          <Box mono flexDirection="column">
            {draw(pose(a, false, t)).map(line => (
              <Text color={ORANGE}>{line}</Text>
            ))}
          </Box>
        </Button>
        <Text dimColor>{say}</Text>
        <Text dimColor>Click-uri: {n}</Text>
      </Box>
    )
  })

  on('command.run', { command: 'mascot' }, async $ => {
    await update($, isHidden, () => false)
    const r = await $.ui.open({ id: 'mascot', title: 'Mascotă' })
    return {
      text: r.isPlaced
        ? 'Panoul Mascotă e deschis.'
        : 'Ecranul tău nu desenează panouri de mod-uri, deci mascota nu poate apărea aici.',
    }
  })
}
