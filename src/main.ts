import { createApp } from 'vue'
import { createPinia } from 'pinia'
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
import './style.css'
import App from './App.vue'
import { createVuetify } from 'vuetify'
import {
  VAlert,
  VApp,
  VAppBar,
  VAvatar,
  VBtn,
  VCard,
  VCardItem,
  VCardSubtitle,
  VCardText,
  VCardTitle,
  VChip,
  VCol,
  VContainer,
  VDivider,
  VForm,
  VIcon,
  VList,
  VListItem,
  VListItemSubtitle,
  VListItemTitle,
  VMain,
  VMenu,
  VProgressCircular,
  VRow,
  VSheet,
  VTextarea,
  VTextField,
  VTooltip,
} from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { aliases, mdi } from 'vuetify/iconsets/mdi'
import { router } from './router'

const vuetify = createVuetify({
  components: {
    VAlert,
    VApp,
    VAppBar,
    VAvatar,
    VBtn,
    VCard,
    VCardItem,
    VCardSubtitle,
    VCardText,
    VCardTitle,
    VChip,
    VCol,
    VContainer,
    VDivider,
    VForm,
    VIcon,
    VList,
    VListItem,
    VListItemSubtitle,
    VListItemTitle,
    VMain,
    VMenu,
    VProgressCircular,
    VRow,
    VSheet,
    VTextarea,
    VTextField,
    VTooltip,
  },
  directives,
  theme: {
    defaultTheme: 'grocer',
    themes: {
      grocer: {
        dark: false,
        colors: {
          primary: '#356b52',
          secondary: '#e5eee7',
          background: '#f5f7f3',
          surface: '#ffffff',
          error: '#b3261e',
        },
      },
      grocerDark: {
        dark: true,
        colors: {
          primary: '#a7d8b6',
          secondary: '#27372d',
          background: '#111713',
          surface: '#1a221d',
          error: '#f2b8b5',
        },
      },
    },
  },
  icons: {
    defaultSet: 'mdi',
    aliases,
    sets: { mdi },
  },
})

createApp(App).use(createPinia()).use(vuetify).use(router).mount('#app')
