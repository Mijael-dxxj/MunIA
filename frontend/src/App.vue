
<script setup>
import { ref, computed, onMounted } from 'vue'
import { obtenerCiudadanos } from './services/ciudadanos'
import { obtenerTramites } from './services/tramites'
import TramitesView from './components/TramitesView.vue'
import DocumentosView from './components/DocumentosView.vue'
import MachineLearningView from './components/MachineLearningView.vue'
import ReportesView from './components/ReportesView.vue'
import CiudadanosView from './components/CiudadanosView.vue'
import SeleccionCVView from './components/SeleccionCVView.vue'
import LoginView from './components/LoginView.vue'
import { iniciarSesion, obtenerPerfil, cerrarSesion } from './services/auth'
import ConfiguracionView from './components/ConfiguracionView.vue'

import {
  LayoutDashboard,
  Files,
  ClipboardList,
  Users,
  BrainCircuit,
  Bell,
  Search,
  Settings,
  LogOut,
  Clock3,
  CheckCircle2,
  AlertTriangle,
  Menu,
  X,
  ChevronRight,
  Plus,
  ArrowUpRight,
  BriefcaseBusiness,
  ChartNoAxesCombined
} from 'lucide-vue-next'


import {
  obtenerNotificaciones,
  contarNotificacionesNoLeidas,
  marcarNotificacionLeida,
  marcarTodasLeidas,
} from './services/notificaciones'


// Datos del backend
const ciudadanos = ref([])
const tramites = ref([])
const cargando = ref(true)
const error = ref('')

const mostrarNotificaciones = ref(false)
const ciudadanoNotificacionesId = ref('')
const notificaciones = ref([])
const totalNoLeidas = ref(0)
const cargandoNotificaciones = ref(false)
const errorNotificaciones = ref('')

const cargarNotificaciones = async () => {
  if (!ciudadanoNotificacionesId.value) {
    notificaciones.value = []
    totalNoLeidas.value = 0
    return
  }

  cargandoNotificaciones.value = true
  errorNotificaciones.value = ''

  try {
    const id = ciudadanoNotificacionesId.value

    const [lista, cantidad] = await Promise.all([
      obtenerNotificaciones(id),
      contarNotificacionesNoLeidas(id),
    ])

    notificaciones.value = lista
    totalNoLeidas.value = cantidad
  } catch (err) {
    errorNotificaciones.value =
      'No se pudieron cargar las notificaciones.'
    console.error(err)
  } finally {
    cargandoNotificaciones.value = false
  }
}

const seleccionarCiudadanoNotificaciones = async (id) => {
  ciudadanoNotificacionesId.value = id
  await cargarNotificaciones()
}

const leerNotificacion = async (notificacion) => {
  try {
    await marcarNotificacionLeida(notificacion.id)
    await cargarNotificaciones()
  } catch (err) {
    console.error('Error al marcar notificación:', err)
  }
}

const leerTodasNotificaciones = async () => {
  if (!ciudadanoNotificacionesId.value) return

  try {
    await marcarTodasLeidas(ciudadanoNotificacionesId.value)
    await cargarNotificaciones()
  } catch (err) {
    console.error('Error al marcar todas como leídas:', err)
  }
}

const usuarioActual = ref(null)
const loginRef = ref(null)

const manejarLogin = async ({ correo, password }) => {
  try {
    const respuesta = await iniciarSesion(correo, password)

    localStorage.setItem('munia_token', respuesta.access_token)
    localStorage.setItem('munia_usuario', JSON.stringify(respuesta.user))

    usuarioActual.value = respuesta.user

    await cargarDashboard()
  } catch (err) {
    const mensaje =
      err.response?.status === 401
        ? 'Correo o contraseña incorrectos.'
        : 'No se pudo conectar con el servidor.'

    loginRef.value?.mostrarError(mensaje)
  }
}

const salirDelSistema = () => {
  cerrarSesion()
  usuarioActual.value = null
  ciudadanos.value = []
  tramites.value = []
  notificaciones.value = []
  totalNoLeidas.value = 0
  mostrarNotificaciones.value = false
  activeMenu.value = 'Dashboard'
}


// Navegación
const activeMenu = ref('Dashboard')
const mobileMenu = ref(false)
const search = ref('')
const mostrarAvisoIntelligence = ref(false)

// Estadísticas reales
const totalCiudadanos = computed(() => ciudadanos.value.length)

const totalTramites = computed(() => tramites.value.length)

const tramitesPendientes = computed(() =>
  tramites.value.filter(t =>
    String(t.estado).toLowerCase() === 'pendiente'
  ).length
)

const tramitesCriticos = computed(() =>
  tramites.value.filter(t =>
    String(t.prioridad).toLowerCase() === 'critica'
  ).length
)

const tramitesCompletados = computed(() =>
  tramites.value.filter(t =>
    ['completado', 'completada', 'finalizado', 'finalizada']
      .includes(String(t.estado).toLowerCase())
  ).length
)

const tramitesEnProceso = computed(() =>
  tramites.value.filter(t =>
    ['en proceso', 'en_proceso', 'proceso']
      .includes(String(t.estado).toLowerCase())
  ).length
)

// Carga de información
const cargarDashboard = async () => {
  cargando.value = true
  error.value = ''

  try {
    const [listaCiudadanos, listaTramites] = await Promise.all([
      obtenerCiudadanos(),
      obtenerTramites()
    ])

    ciudadanos.value = listaCiudadanos
    tramites.value = listaTramites
  } catch (err) {
    error.value = 'No se pudieron cargar los datos del servidor.'
    console.error('Error al cargar el dashboard:', err)
  } finally {
    cargando.value = false
  }
}

onMounted(async () => {
  const token = localStorage.getItem('munia_token')

  if (!token) return

  try {
    usuarioActual.value = await obtenerPerfil()
    await cargarDashboard()
  } catch (err) {
    cerrarSesion()
    usuarioActual.value = null
  }
})

// Menú lateral
const menuItems = [
  { name: 'Dashboard', icon: LayoutDashboard },
  { name: 'Trámites', icon: ClipboardList },
  { name: 'Documentos', icon: Files },
  { name: 'Ciudadanos', icon: Users },
  { name: 'Selección de CV', icon: BriefcaseBusiness },
  { name: 'Machine Learning', icon: BrainCircuit },
  { name: 'Reportes', icon: ChartNoAxesCombined }
]

// Tarjetas estadísticas
const stats = computed(() => [
  {
    title: 'Ciudadanos registrados',
    value: totalCiudadanos.value,
    change: 'Base de datos',
    icon: Users,
    color: 'blue'
  },
  {
    title: 'Trámites registrados',
    value: totalTramites.value,
    change: 'Base de datos',
    icon: ClipboardList,
    color: 'amber'
  },
  {
    title: 'Trámites pendientes',
    value: tramitesPendientes.value,
    change: 'Por atender',
    icon: Clock3,
    color: 'green'
  },
  {
    title: 'Prioridad crítica',
    value: tramitesCriticos.value,
    change: 'Requieren atención',
    icon: AlertTriangle,
    color: 'red'
  }
])

// Nombre del ciudadano asociado al trámite
function obtenerNombreCiudadano(tramite) {
  const ciudadano = ciudadanos.value.find(
    c => c.id === tramite.ciudadano_id
  )

  if (ciudadano) {
    return `${ciudadano.nombres} ${ciudadano.apellidos}`
  }

  return 'Ciudadano no encontrado'
}

// Formato de fecha
function formatearFecha(fecha) {
  if (!fecha) return 'Sin fecha'

  const fechaObj = new Date(fecha)

  if (Number.isNaN(fechaObj.getTime())) {
    return 'Fecha no disponible'
  }

  return fechaObj.toLocaleDateString('es-PE')
}

// Normalización de estados y prioridades
function obtenerEstado(estado) {
  const valor = String(estado || '').toLowerCase()

  if (['completado', 'completada', 'finalizado', 'finalizada'].includes(valor)) {
    return 'Completado'
  }

  if (['en proceso', 'en_proceso', 'proceso'].includes(valor)) {
    return 'En proceso'
  }

  if (valor === 'pendiente') {
    return 'Pendiente'
  }

  return estado || 'Sin estado'
}

function obtenerPrioridad(prioridad) {
  const valor = String(prioridad || '').toLowerCase()

  if (['critica', 'crítica'].includes(valor)) {
    return 'Crítica'
  }

  if (valor === 'alta') {
    return 'Alta'
  }

  return 'Normal'
}

// Trámites filtrados para la tabla
const filteredRequests = computed(() => {
  const term = search.value.toLowerCase().trim()

  return tramites.value
    .filter(tramite => {
      const ciudadano = obtenerNombreCiudadano(tramite)

      return (
        String(tramite.codigo || '').toLowerCase().includes(term) ||
        String(tramite.asunto || '').toLowerCase().includes(term) ||
        String(tramite.tipo || '').toLowerCase().includes(term) ||
        ciudadano.toLowerCase().includes(term)
      )
    })
    .slice()
    .sort((a, b) => new Date(b.fecha_registro) - new Date(a.fecha_registro))
})

function statusClass(status) {
  return {
    'Completado': 'bg-green-50 text-green-700',
    'En proceso': 'bg-blue-50 text-blue-700',
    'Pendiente': 'bg-amber-50 text-amber-700'
  }[status] || 'bg-gray-100 text-gray-600'
}

function priorityClass(priority) {
  return {
    'Crítica': 'bg-red-50 text-red-700',
    'Alta': 'bg-orange-50 text-orange-700',
    'Normal': 'bg-gray-100 text-gray-600'
  }[priority] || 'bg-gray-100 text-gray-600'
}

// Porcentajes del resumen
const porcentajeCompletados = computed(() =>
  totalTramites.value
    ? Math.round(tramitesCompletados.value / totalTramites.value * 100)
    : 0
)

const porcentajeEnProceso = computed(() =>
  totalTramites.value
    ? Math.round(tramitesEnProceso.value / totalTramites.value * 100)
    : 0
)

const porcentajePendientes = computed(() =>
  totalTramites.value
    ? Math.round(tramitesPendientes.value / totalTramites.value * 100)
    : 0
)
</script>

<template>
  <LoginView
    v-if="!usuarioActual"
    ref="loginRef"
    @login="manejarLogin"
  />

  <div v-else class="min-h-screen bg-[#f5f7fb]">

    <!-- Mobile overlay -->
    <div
      v-if="mobileMenu"
      @click="mobileMenu = false"
      class="fixed inset-0 z-40 bg-black/40 lg:hidden"
    ></div>

    <!-- Sidebar -->
    <aside
      class="fixed inset-y-0 left-0 z-50 flex w-64 flex-col
      border-r border-gray-100 bg-white transition-transform
      duration-300 lg:translate-x-0"
      :class="mobileMenu ? 'translate-x-0' : '-translate-x-full'"
    >
      <div class="flex h-20 items-center justify-between px-6">
        <div class="flex items-center gap-3">
          <div class="flex h-10 w-10 items-center justify-center
          rounded-xl bg-blue-700 text-white">
            <BrainCircuit :size="24" />
          </div>

          <div>
            <h1 class="text-xl font-bold tracking-tight text-gray-900">
              Mun<span class="text-blue-700">IA</span>
            </h1>
            <p class="text-[10px] font-medium tracking-wider text-gray-400">
              GESTIÓN INTELIGENTE
            </p>
          </div>
        </div>

        <button @click="mobileMenu = false" class="lg:hidden">
          <X :size="21" />
        </button>
      </div>

      <div class="mx-5 mt-4 rounded-xl bg-blue-50 p-3">
        <p class="text-xs font-semibold text-blue-800">
          Municipalidad Provincial
        </p>
        <p class="mt-1 text-xs text-blue-600">
          Sistema administrativo
        </p>
      </div>

      <div class="px-5 pb-2 pt-8">
        <p class="text-[10px] font-bold tracking-[0.15em] text-gray-400">
          MENÚ PRINCIPAL
        </p>
      </div>

      <nav class="flex-1 space-y-1 overflow-y-auto px-3">
        <button
          v-for="item in menuItems"
          :key="item.name"
          @click="activeMenu = item.name; mobileMenu = false"
          class="flex w-full items-center gap-3 rounded-xl px-3 py-3
          text-sm font-medium transition"
          :class="activeMenu === item.name
            ? 'bg-blue-700 text-white shadow-md shadow-blue-200'
            : 'text-gray-500 hover:bg-gray-50 hover:text-gray-900'"
        >
          <component :is="item.icon" :size="19" />
          {{ item.name }}

          <ChevronRight
            v-if="activeMenu === item.name"
            :size="16"
            class="ml-auto"
          />
        </button>
      </nav>

      <div class="border-t border-gray-100 p-4">
        <button
          @click="activeMenu = 'Configuración'; mobileMenu = false"
          class="flex w-full items-center gap-3 rounded-xl p-3 text-sm transition"
          :class="activeMenu === 'Configuración'
            ? 'bg-blue-50 text-blue-700'
            : 'text-gray-500 hover:bg-gray-50'"
        >
          <Settings :size="19" />
          Configuración
        </button>

        <div class="mt-3 flex items-center gap-3 rounded-xl bg-gray-50 p-3">
          <div class="flex h-9 w-9 items-center justify-center rounded-full bg-blue-100 text-sm font-bold text-blue-700">
            {{ (usuarioActual?.nombre || 'AD').slice(0, 2).toUpperCase() }}
          </div>

          <div class="min-w-0 flex-1">
            <p class="truncate text-xs font-bold text-gray-800">
              {{ usuarioActual?.nombre }}
            </p>
            <p class="truncate text-[10px] text-gray-400">
              {{ usuarioActual?.correo }}
            </p>
          </div>

          <button
            @click="salirDelSistema"
            title="Cerrar sesión"
            class="rounded-lg p-2 text-gray-400 transition hover:bg-red-50 hover:text-red-600"
          >
            <LogOut :size="17" />
          </button>
        </div>
      </div>
    </aside>

    <!-- Main content -->
    <main class="min-h-screen lg:ml-64">

      <!-- Header -->
      <header class="sticky top-0 z-30 flex h-20 items-center
      justify-between border-b border-gray-100 bg-white/95
      px-4 backdrop-blur-md sm:px-8">

        <div class="flex items-center gap-3">
          <button @click="mobileMenu = true" class="text-gray-600 lg:hidden">
            <Menu :size="24" />
          </button>

          <div>
            <h2 class="text-lg font-bold text-gray-900">
              {{ activeMenu }}
            </h2>
            <p class="hidden text-xs text-gray-400 sm:block">
              Municipalidad Provincial de Yau
            </p>
          </div>
        </div>

        <div class="flex items-center gap-3 sm:gap-5">
          <button
            @click="mostrarAvisoIntelligence = true"
            class="hidden items-center gap-2 rounded-xl bg-gray-50
            px-3 py-2 transition hover:bg-blue-50 hover:text-blue-700 md:flex"
            title="MunIA Intelligence"
          >
            <Search :size="16" class="text-gray-400" />
            <span class="text-xs text-gray-500">MunIA Intelligence</span>
          </button>
          
          <button
            @click="mostrarNotificaciones = !mostrarNotificaciones"
            class="relative rounded-xl p-2 text-gray-500 hover:bg-gray-50"
            title="Notificaciones"
          >
            <Bell :size="21" />

            <span
              v-if="totalNoLeidas > 0"
              class="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-red-500 px-1 text-[10px] font-bold text-white"
            >
              {{ totalNoLeidas }}
            </span>
          </button>


          <div class="h-9 w-9 rounded-full bg-blue-100 p-2
          text-center text-xs font-bold text-blue-700">
            AD
          </div>
        </div>
      </header>

<div
  v-if="mostrarNotificaciones"
  class="absolute right-4 z-40 mt-2 w-[min(92vw,420px)] rounded-2xl border border-gray-200 bg-white p-5 shadow-xl sm:right-8"
>
  <div class="mb-4 flex items-center justify-between">
    <div>
      <h3 class="font-bold text-gray-900">Notificaciones</h3>
      <p class="text-xs text-gray-500">
        Avisos sobre los trámites de los ciudadanos
      </p>
    </div>

    <button
      @click="mostrarNotificaciones = false"
      class="rounded-lg p-2 text-gray-400 hover:bg-gray-100"
    >
      <X :size="18" />
    </button>
  </div>



  <label class="mb-2 block text-sm font-medium text-gray-700">
    Seleccionar ciudadano
  </label>

  <select
    :value="ciudadanoNotificacionesId"
    @change="seleccionarCiudadanoNotificaciones($event.target.value)"
    class="mb-4 w-full rounded-xl border border-gray-200 p-3 text-sm outline-none focus:border-blue-500"
  >
    <option value="">Selecciona un ciudadano</option>
    <option
      v-for="ciudadano in ciudadanos"
      :key="ciudadano.id"
      :value="ciudadano.id"
    >
      {{ ciudadano.nombres }} {{ ciudadano.apellidos }}
    </option>
  </select>

  <div
    v-if="ciudadanoNotificacionesId && totalNoLeidas > 0"
    class="mb-3 flex justify-end"
  >
    <button
      @click="leerTodasNotificaciones"
      class="text-xs font-semibold text-blue-600 hover:text-blue-800"
    >
      Marcar todas como leídas
    </button>
  </div>

  <p v-if="cargandoNotificaciones" class="py-5 text-center text-sm text-gray-500">
    Cargando notificaciones...
  </p>

  <p v-else-if="errorNotificaciones" class="py-5 text-center text-sm text-red-500">
    {{ errorNotificaciones }}
  </p>

  <p
    v-else-if="!ciudadanoNotificacionesId"
    class="py-5 text-center text-sm text-gray-400"
  >
    Selecciona un ciudadano para consultar sus avisos.
  </p>

  <p
    v-else-if="notificaciones.length === 0"
    class="py-5 text-center text-sm text-gray-400"
  >
    Este ciudadano todavía no tiene notificaciones.
  </p>

  <div v-else class="max-h-80 space-y-3 overflow-y-auto">
    <div
      v-for="notificacion in notificaciones"
      :key="notificacion.id"
      class="rounded-xl border p-3"
      :class="notificacion.leida ? 'border-gray-100 bg-white' : 'border-blue-100 bg-blue-50'"
    >
      <div class="flex items-start justify-between gap-2">
        <p class="text-sm font-semibold text-gray-800">
          {{ notificacion.titulo }}
        </p>

        <span
          v-if="!notificacion.leida"
          class="mt-1 h-2 w-2 shrink-0 rounded-full bg-blue-500"
        ></span>
      </div>

      <p class="mt-1 text-xs leading-5 text-gray-600">
        {{ notificacion.mensaje }}
      </p>

      <div class="mt-2 flex items-center justify-between">
        <span class="text-[10px] text-gray-400">
          {{ new Date(notificacion.fecha_creacion).toLocaleString('es-PE') }}
        </span>

        <button
          v-if="!notificacion.leida"
          @click="leerNotificacion(notificacion)"
          class="text-xs font-medium text-blue-600 hover:underline"
        >
          Marcar como leída
        </button>
      </div>
    </div>
  </div>
</div>

<!-- Aviso de MunIA Intelligence -->
<div
  v-if="mostrarAvisoIntelligence"
  class="fixed inset-0 z-[100] flex items-center justify-center
  bg-black/40 p-4"
  @click.self="mostrarAvisoIntelligence = false"
>
  <div class="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl">

    <div class="mb-4 flex h-12 w-12 items-center justify-center
    rounded-xl bg-blue-100 text-blue-700">
      <BrainCircuit :size="25" />
    </div>

    <h3 class="text-lg font-bold text-gray-900">
      MunIA Intelligence
    </h3>

    <p class="mt-2 text-sm leading-6 text-gray-500">
      Estamos trabajando en esta funcionalidad para ofrecerte
      un asistente inteligente que facilite la gestión municipal.
    </p>

    <div class="mt-4 rounded-xl bg-blue-50 p-3">
      <p class="text-xs font-semibold text-blue-700">
        Próximamente disponible
      </p>
    </div>

    <button
      @click="mostrarAvisoIntelligence = false"
      class="mt-5 w-full rounded-xl bg-blue-600 px-4 py-3
      text-sm font-semibold text-white transition hover:bg-blue-700"
    >
      Entendido
    </button>

  </div>
</div>

      <div class="p-4 sm:p-8">

        <TramitesView v-if="activeMenu === 'Trámites'" />

        <DocumentosView
          v-else-if="activeMenu === 'Documentos'"
        />

        <MachineLearningView
          v-else-if="activeMenu === 'Machine Learning'"
        />

        <ReportesView
          v-else-if="activeMenu === 'Reportes'"
        />

        <CiudadanosView
          v-if="activeMenu === 'Ciudadanos'"
        />

        <SeleccionCVView
          v-else-if="activeMenu === 'Selección de CV'"
        />

        <ConfiguracionView
          v-if="activeMenu === 'Configuración'"
          :usuario="usuarioActual"
          @perfil-actualizado="usuarioActual = $event"
        />

        <template v-else-if="activeMenu === 'Dashboard'">

        <!-- Welcome -->
        <section class="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <p class="text-sm font-medium text-blue-700">
              PANEL DE CONTROL
            </p>

            <h1 class="mt-1 text-2xl font-bold text-gray-900 sm:text-3xl">
              ¡Bienvenido a MunIA!
            </h1>

            <p class="mt-2 text-sm text-gray-500">
              Resumen general de la gestión municipal.
            </p>
          </div>

          <button class="flex items-center justify-center gap-2
          rounded-xl bg-blue-700 px-5 py-3 text-sm font-semibold
          text-white shadow-lg shadow-blue-100 transition
          hover:bg-blue-800">
            <Plus :size="18" />
            Nuevo trámite
          </button>
        </section>

        <!-- Loading -->
        <div
          v-if="cargando"
          class="mb-5 rounded-xl bg-blue-50 p-4 text-sm text-blue-700"
        >
          Cargando información desde el servidor...
        </div>

        <!-- Error -->
        <div
          v-else-if="error"
          class="mb-5 flex items-center justify-between rounded-xl
          bg-red-50 p-4 text-sm text-red-700"
        >
          <span>{{ error }}</span>

          <button
            @click="cargarDashboard"
            class="font-bold underline"
          >
            Reintentar
          </button>
        </div>

        <!-- Statistics -->
        <section class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <article
            v-for="stat in stats"
            :key="stat.title"
            class="rounded-2xl border border-gray-100 bg-white p-5
            shadow-sm transition hover:-translate-y-1 hover:shadow-md"
          >
            <div class="flex items-center justify-between">
              <div
                class="flex h-11 w-11 items-center justify-center rounded-xl"
                :class="{
                  'bg-blue-50 text-blue-700': stat.color === 'blue',
                  'bg-amber-50 text-amber-700': stat.color === 'amber',
                  'bg-green-50 text-green-700': stat.color === 'green',
                  'bg-red-50 text-red-700': stat.color === 'red'
                }"
              >
                <component :is="stat.icon" :size="22" />
              </div>

              <ArrowUpRight :size="18" class="text-gray-300" />
            </div>

            <p class="mt-5 text-sm text-gray-500">
              {{ stat.title }}
            </p>

            <div class="mt-1 flex flex-wrap items-end justify-between gap-2">
              <h3 class="text-3xl font-bold tracking-tight text-gray-900">
                {{ stat.value }}
              </h3>

              <span class="text-xs font-medium text-gray-500">
                {{ stat.change }}
              </span>
            </div>
          </article>
        </section>

        <!-- Analytics -->
        <section class="mt-7 grid grid-cols-1 gap-5 xl:grid-cols-3">

          <div class="rounded-2xl border border-gray-100 bg-white p-6 xl:col-span-2">
            <div class="flex items-center justify-between">
              <div>
                <h3 class="font-bold text-gray-900">
                  Resumen de trámites
                </h3>

                <p class="mt-1 text-xs text-gray-400">
                  Distribución de solicitudes registradas
                </p>
              </div>

              <span class="rounded-lg bg-gray-50 px-3 py-2 text-xs text-gray-500">
                Datos de PostgreSQL
              </span>
            </div>

            <div class="mt-7 space-y-6">
              <div>
                <div class="mb-2 flex justify-between text-sm">
                  <span class="font-medium text-gray-600">Completados</span>
                  <span class="font-bold text-gray-800">
                    {{ porcentajeCompletados }}%
                  </span>
                </div>

                <div class="h-3 overflow-hidden rounded-full bg-gray-100">
                  <div
                    class="h-full rounded-full bg-green-500 transition-all"
                    :style="{ width: `${porcentajeCompletados}%` }"
                  ></div>
                </div>
              </div>

              <div>
                <div class="mb-2 flex justify-between text-sm">
                  <span class="font-medium text-gray-600">En proceso</span>
                  <span class="font-bold text-gray-800">
                    {{ porcentajeEnProceso }}%
                  </span>
                </div>

                <div class="h-3 overflow-hidden rounded-full bg-gray-100">
                  <div
                    class="h-full rounded-full bg-blue-600 transition-all"
                    :style="{ width: `${porcentajeEnProceso}%` }"
                  ></div>
                </div>
              </div>

              <div>
                <div class="mb-2 flex justify-between text-sm">
                  <span class="font-medium text-gray-600">Pendientes</span>
                  <span class="font-bold text-gray-800">
                    {{ porcentajePendientes }}%
                  </span>
                </div>

                <div class="h-3 overflow-hidden rounded-full bg-gray-100">
                  <div
                    class="h-full rounded-full bg-amber-500 transition-all"
                    :style="{ width: `${porcentajePendientes}%` }"
                  ></div>
                </div>
              </div>
            </div>

            <div class="mt-8 flex flex-wrap gap-5 border-t border-gray-100 pt-5">
              <span class="flex items-center gap-2 text-xs text-gray-500">
                <span class="h-2.5 w-2.5 rounded-full bg-green-500"></span>
                Completados
              </span>

              <span class="flex items-center gap-2 text-xs text-gray-500">
                <span class="h-2.5 w-2.5 rounded-full bg-blue-600"></span>
                En proceso
              </span>

              <span class="flex items-center gap-2 text-xs text-gray-500">
                <span class="h-2.5 w-2.5 rounded-full bg-amber-500"></span>
                Pendientes
              </span>
            </div>
          </div>

          <!-- AI Card -->
          <div class="relative overflow-hidden rounded-2xl bg-gradient-to-br
          from-blue-800 to-indigo-950 p-6 text-white">
            <div class="absolute -right-12 -top-12 h-44 w-44
            rounded-full bg-blue-400/20 blur-3xl"></div>

            <div class="relative">
              <div class="flex h-12 w-12 items-center justify-center
              rounded-xl bg-white/15">
                <BrainCircuit :size="27" />
              </div>

              <p class="mt-6 text-xs font-semibold tracking-wider text-blue-200">
                MUNIA INTELLIGENCE
              </p>

              <h3 class="mt-2 text-2xl font-bold">
                Inteligencia artificial para una mejor gestión
              </h3>

              <p class="mt-3 text-sm leading-6 text-blue-100">
                El sistema analiza las características de los trámites
                para estimar su prioridad y apoyar la toma de decisiones.
              </p>

              <div class="mt-6 rounded-xl border border-white/15
              bg-white/10 p-4">
                <div class="flex items-center justify-between">
                  <span class="text-xs text-blue-100">
                    Motor predictivo
                  </span>

                  <span class="rounded-full bg-amber-400/20 px-2 py-1
                  text-[10px] text-amber-200">
                    Modelo académico
                  </span>
                </div>

                <p class="mt-2 text-sm font-semibold">
                  Modelo de priorización ML
                </p>
              </div>
            </div>
          </div>
        </section>

        <!-- Requests table -->
        <section class="mt-7 overflow-hidden rounded-2xl border
        border-gray-100 bg-white shadow-sm">

          <div class="flex flex-col justify-between gap-4 border-b
          border-gray-100 p-5 sm:flex-row sm:items-center">
            <div>
              <h3 class="font-bold text-gray-900">
                Solicitudes recientes
              </h3>

              <p class="mt-1 text-xs text-gray-400">
                Seguimiento de trámites municipales registrados
              </p>
            </div>

            <div class="flex flex-wrap gap-2">
              <div class="flex items-center gap-2 rounded-lg
              border border-gray-200 px-3 py-2">
                <Search :size="15" class="text-gray-400" />

                <input
                  v-model="search"
                  placeholder="Buscar solicitud..."
                  class="w-36 text-xs outline-none sm:w-48"
                />
              </div>

              <button
                @click="cargarDashboard"
                class="rounded-lg bg-blue-50 px-3 py-2
                text-xs font-semibold text-blue-700 hover:bg-blue-100"
              >
                Actualizar
              </button>
            </div>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full min-w-[750px] text-left">
              <thead class="bg-gray-50 text-[11px] uppercase
              tracking-wider text-gray-400">
                <tr>
                  <th class="px-6 py-4">Código</th>
                  <th class="px-6 py-4">Ciudadano</th>
                  <th class="px-6 py-4">Tipo de trámite</th>
                  <th class="px-6 py-4">Fecha</th>
                  <th class="px-6 py-4">Prioridad</th>
                  <th class="px-6 py-4">Estado</th>
                </tr>
              </thead>

              <tbody class="divide-y divide-gray-50">
                <tr
                  v-for="request in filteredRequests"
                  :key="request.id"
                  class="transition hover:bg-gray-50/70"
                >
                  <td class="px-6 py-4 text-xs font-bold text-blue-700">
                    {{ request.codigo }}
                  </td>

                  <td class="px-6 py-4 text-xs font-semibold text-gray-800">
                    {{ obtenerNombreCiudadano(request) }}
                  </td>

                  <td class="px-6 py-4 text-xs text-gray-500">
                    {{ request.tipo }}
                  </td>

                  <td class="px-6 py-4 text-xs text-gray-500">
                    {{ formatearFecha(request.fecha_registro) }}
                  </td>

                  <td class="px-6 py-4">
                    <span
                      class="rounded-full px-2.5 py-1 text-[10px]
                      font-semibold"
                      :class="priorityClass(obtenerPrioridad(request.prioridad))"
                    >
                      {{ obtenerPrioridad(request.prioridad) }}
                    </span>
                  </td>

                  <td class="px-6 py-4">
                    <span
                      class="rounded-full px-2.5 py-1 text-[10px]
                      font-semibold"
                      :class="statusClass(obtenerEstado(request.estado))"
                    >
                      {{ obtenerEstado(request.estado) }}
                    </span>
                  </td>
                </tr>

                <tr v-if="!cargando && filteredRequests.length === 0">
                  <td
                    colspan="6"
                    class="px-6 py-10 text-center text-sm text-gray-400"
                  >
                    {{ search
                      ? 'No se encontraron solicitudes con esa búsqueda.'
                      : 'Todavía no hay trámites registrados.'
                    }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="border-t border-gray-100 px-6 py-4">
            <p class="text-xs text-gray-400">
              Mostrando {{ filteredRequests.length }}
              de {{ totalTramites }} trámites registrados.
            </p>
          </div>
        </section>

          <footer class="py-8 text-center text-xs text-gray-400">
            © 2026 MunIA — Sistema Inteligente de Gestión Municipal.
            <br />
            Prototipo académico.
          </footer>
        </template>
      </div>
    </main>
  </div>
</template>
