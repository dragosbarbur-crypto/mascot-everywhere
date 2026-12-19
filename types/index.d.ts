export type Action = 'none' | 'wave' | 'dance' | 'jump' | 'spin' | 'happy' | 'sleep'

declare module 'claude-code' {
  interface PluginState {
    'mascot-everywhere': {
      action: Action
      until: number
      tick: number
      lastActive: number
      clicks: number
      isHidden: boolean
    }
  }
}
