
<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  BrainCircuit,
  RefreshCw,
  Search,
  AlertCircle,
  CheckCircle2,
  Activity,
  Clock3,
  FileCheck,
  ShieldAlert,
  Sparkles
} from 'lucide-vue-next'

import { obtenerTramites } from '../services/tramites'
import {
  obtenerEstadoModelo,
  clasificarTramite
} from '../services/machineLearning'

const tramites = ref([])
const estadoModelo = ref(null)
const cargando = ref(false)
const error = ref('')
const mensaje = ref('')
const busqueda = ref('')
const clasificandoId = ref(null)
const ultimaClasificacion = ref(null)

const tramitesFiltrados = computed(() => {
  const termino = busqueda.value.toLowerCase().trim()

  return tramites.value.filter(tramite =>
    String(tramite.codigo || '').toLowerCase().includes(termino) ||
    String(tramite.asunto || '').toLowerCase().includes(termino) ||
    String(tramite.tipo || '').toLowerCase().includes(termino)
  )
})

const totalTramites = computed(() => tramites.value.length)

const totalCriticos = computed(() =>
  tramites.value.filter(t => t.prioridad === 'critica').length
)

const totalAltos = computed(() =>
  tramites.value.filter(t => t.prioridad === 'alta').length
)

const totalNormales = computed(() =>
  tramites.value.filter(t => t.prioridad === 'normal').length
)

function nombrePrioridad(prioridad) {
  const nombres = {
    critica: 'Crítica',
    alta: 'Alta',
    normal: 'Normal'
  }

  return nombres[prioridad] || prioridad || 'Sin clasificar'
}

function colorPrioridad(prioridad) {
  const colores = {
    critica: 'bg-red-50 text-red-700',
    alta: 'bg-amber-50 text-amber-700',
    normal: 'bg-green-50 text-green-700'
  }

  return colores[prioridad] || 'bg-gray-100 text-gray-600'
}

function porcentaje(valor) {
  if (valor === undefined || valor === null) return '—'
  return `${(valor * 100).toFixed(2)}%`
}

async function cargarDatos() {
  cargando.value = true
  error.value = ''

  try {
    const [listaTramites, estado] = await Promise.all([
      obtenerTramites(),
      obtenerEstadoModelo()
    ])

    tramites.value = listaTramites
    estadoModelo.value = estado
  } catch (err) {
    console.error('Error al cargar Machine Learning:', err)
    error.value = 'No se pudieron cargar los datos del modelo.'
  } finally {
    cargando.value = false
  }
}

async function ejecutarClasificacion(tramite) {
  error.value = ''
  mensaje.value = ''
  clasificandoId.value = tramite.id

  try {
    const resultado = await clasificarTramite(tramite.id)

    ultimaClasificacion.value = resultado
    mensaje.value = `El trámite ${resultado.codigo} fue clasificado correctamente.`

    await cargarDatos()
  } catch (err) {
    console.error('Error al clasificar trámite:', err)

    error.value =
      err.response?.data?.detail ||
      'No se pudo realizar la clasificación del trámite.'
  } finally {
    clasificandoId.value = null
  }
}

onMounted(cargarDatos)
</script>

<template>
  <div class="space-y-7">

    <!-- Encabezado -->
    <section class="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
      <div>
        <p class="text-sm font-medium text-blue-700">
          INTELIGENCIA ARTIFICIAL
        </p>

        <h1 class="mt-1 text-2xl font-bold text-gray-900">
          Machine Learning
        </h1>

        <p class="mt-2 text-sm text-gray-500">
          Clasificación inteligente de prioridades de trámites municipales.
        </p>
      </div>

      <button
        @click="cargarDatos"
        :disabled="cargando"
        class="flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm font-semibold text-gray-600 hover:bg-gray-50 disabled:opacity-50"
      >
        <RefreshCw :size="17" />
        Actualizar
      </button>
    </section>

    <!-- Mensajes -->
    <div
      v-if="error"
      class="flex items-center gap-2 rounded-xl border border-red-100 bg-red-50 p-4 text-sm text-red-700"
    >
      <AlertCircle :size="18" />
      {{ error }}
    </div>

    <div
      v-if="mensaje"
      class="flex items-center gap-2 rounded-xl border border-green-100 bg-green-50 p-4 text-sm text-green-700"
    >
      <CheckCircle2 :size="18" />
      {{ mensaje }}
    </div>

    <!-- Estado del modelo -->
    <section class="rounded-2xl bg-gradient-to-r from-blue-800 to-indigo-800 p-6 text-white shadow-lg">
      <div class="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
        <div class="flex items-start gap-4">
          <div class="rounded-xl bg-white/15 p-3">
            <BrainCircuit :size="30" />
          </div>

          <div>
            <p class="text-sm text-blue-100">Modelo de clasificación</p>

            <h2 class="mt-1 text-2xl font-bold">
              {{ estadoModelo?.modelo || 'Random Forest' }}
            </h2>

            <div class="mt-2 flex items-center gap-2 text-sm text-blue-100">
              <span class="h-2 w-2 rounded-full bg-green-400"></span>
              {{ estadoModelo?.estado || 'Consultando estado...' }}
            </div>
          </div>
        </div>

        <div class="sm:text-right">
          <p class="text-sm text-blue-100">
            Precisión de validación
          </p>

          <p class="mt-1 text-3xl font-bold">
            {{ porcentaje(estadoModelo?.precision_validacion) }}
          </p>

          <p class="mt-1 text-xs text-blue-200">
            Evaluación con datos sintéticos
          </p>
        </div>
      </div>
    </section>

    <!-- Indicadores -->
    <section class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

      <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">Total de trámites</p>
            <h3 class="mt-2 text-3xl font-bold text-gray-900">
              {{ totalTramites }}
            </h3>
          </div>
          <div class="rounded-xl bg-blue-50 p-3 text-blue-700">
            <Activity :size="23" />
          </div>
        </div>
      </article>

      <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">Prioridad crítica</p>
            <h3 class="mt-2 text-3xl font-bold text-red-600">
              {{ totalCriticos }}
            </h3>
          </div>
          <div class="rounded-xl bg-red-50 p-3 text-red-600">
            <ShieldAlert :size="23" />
          </div>
        </div>
      </article>

      <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">Prioridad alta</p>
            <h3 class="mt-2 text-3xl font-bold text-amber-600">
              {{ totalAltos }}
            </h3>
          </div>
          <div class="rounded-xl bg-amber-50 p-3 text-amber-600">
            <Clock3 :size="23" />
          </div>
        </div>
      </article>

      <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">Prioridad normal</p>
            <h3 class="mt-2 text-3xl font-bold text-green-600">
              {{ totalNormales }}
            </h3>
          </div>
          <div class="rounded-xl bg-green-50 p-3 text-green-600">
            <FileCheck :size="23" />
          </div>
        </div>
      </article>

    </section>

    <!-- Resultado de última clasificación -->
    <section
      v-if="ultimaClasificacion"
      class="rounded-2xl border border-blue-100 bg-blue-50/60 p-5"
    >
      <div class="flex items-center gap-2 text-blue-800">
        <Sparkles :size="20" />
        <h2 class="font-bold">Última clasificación realizada</h2>
      </div>

      <div class="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div>
          <p class="text-xs text-gray-500">Código del trámite</p>
          <p class="mt-1 font-semibold text-gray-900">
            {{ ultimaClasificacion.codigo }}
          </p>
        </div>

        <div>
          <p class="text-xs text-gray-500">Prioridad estimada</p>
          <span
            class="mt-1 inline-block rounded-lg px-3 py-1 text-sm font-semibold"
            :class="colorPrioridad(ultimaClasificacion.resultado?.prioridad)"
          >
            {{ nombrePrioridad(ultimaClasificacion.resultado?.prioridad) }}
          </span>
        </div>

        <div>
          <p class="text-xs text-gray-500">Confianza del modelo</p>
          <p class="mt-1 font-semibold text-gray-900">
            {{ porcentaje(ultimaClasificacion.resultado?.confianza) }}
          </p>
        </div>
      </div>

      <p class="mt-4 text-xs text-blue-700">
        Esta estimación es orientativa y requiere revisión humana.
      </p>
    </section>

    <!-- Tabla de trámites -->
    <section class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">

      <div class="flex flex-col justify-between gap-4 border-b border-gray-100 p-5 sm:flex-row sm:items-center">
        <div>
          <h2 class="font-bold text-gray-900">
            Clasificación de trámites
          </h2>
          <p class="mt-1 text-xs text-gray-400">
            Ejecuta el modelo sobre los trámites registrados.
          </p>
        </div>

        <div class="flex items-center gap-2 rounded-xl border border-gray-200 px-3 py-2">
          <Search :size="16" class="text-gray-400" />
          <input
            v-model="busqueda"
            type="text"
            placeholder="Buscar trámite..."
            class="w-44 text-xs outline-none"
          />
        </div>
      </div>

      <div v-if="cargando" class="p-10 text-center text-sm text-gray-400">
        Cargando información...
      </div>

      <div v-else-if="tramitesFiltrados.length === 0" class="p-12 text-center">
        <BrainCircuit :size="38" class="mx-auto text-gray-300" />
        <p class="mt-3 text-sm font-semibold text-gray-600">
          No hay trámites disponibles
        </p>
        <p class="mt-1 text-xs text-gray-400">
          Registra un trámite para poder clasificarlo.
        </p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full min-w-[850px] text-left">
          <thead class="bg-gray-50 text-[11px] uppercase tracking-wider text-gray-400">
            <tr>
              <th class="px-5 py-4">Código</th>
              <th class="px-5 py-4">Asunto</th>
              <th class="px-5 py-4">Tipo</th>
              <th class="px-5 py-4">Indicadores</th>
              <th class="px-5 py-4">Prioridad actual</th>
              <th class="px-5 py-4 text-right">Acción ML</th>
            </tr>
          </thead>

          <tbody class="divide-y divide-gray-50">
            <tr
              v-for="tramite in tramitesFiltrados"
              :key="tramite.id"
              class="transition hover:bg-gray-50/70"
            >
              <td class="px-5 py-4 text-sm font-semibold text-gray-800">
                {{ tramite.codigo }}
              </td>

              <td class="max-w-[220px] px-5 py-4 text-sm text-gray-600">
                {{ tramite.asunto }}
              </td>

              <td class="px-5 py-4 text-sm text-gray-500">
                {{ tramite.tipo }}
              </td>

              <td class="px-5 py-4">
                <div class="flex flex-wrap gap-1.5">
                  <span
                    v-if="tramite.urgente"
                    class="rounded-md bg-red-50 px-2 py-1 text-[10px] font-semibold text-red-700"
                  >
                    Urgente
                  </span>

                  <span
                    v-if="tramite.tipo_critico"
                    class="rounded-md bg-orange-50 px-2 py-1 text-[10px] font-semibold text-orange-700"
                  >
                    Tipo crítico
                  </span>

                  <span
                    v-if="tramite.documentos_completos"
                    class="rounded-md bg-green-50 px-2 py-1 text-[10px] font-semibold text-green-700"
                  >
                    Documentación completa
                  </span>

                  <span
                    v-if="!tramite.urgente && !tramite.tipo_critico && !tramite.documentos_completos"
                    class="text-xs text-gray-400"
                  >
                    Sin indicadores
                  </span>
                </div>
              </td>

              <td class="px-5 py-4">
                <span
                  class="rounded-lg px-3 py-1.5 text-xs font-semibold"
                  :class="colorPrioridad(tramite.prioridad)"
                >
                  {{ nombrePrioridad(tramite.prioridad) }}
                </span>
              </td>

              <td class="px-5 py-4 text-right">
                <button
                  @click="ejecutarClasificacion(tramite)"
                  :disabled="clasificandoId !== null"
                  class="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-700 px-3 py-2 text-xs font-semibold text-white transition hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <BrainCircuit :size="15" />
                  {{
                    clasificandoId === tramite.id
                      ? 'Analizando...'
                      : 'Clasificar'
                  }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="border-t border-gray-100 px-5 py-4">
        <p class="text-xs text-gray-400">
          Mostrando {{ tramitesFiltrados.length }} de {{ tramites.length }} trámites.
        </p>
      </div>
    </section>

    <!-- Advertencia académica -->
    <div class="flex items-start gap-3 rounded-xl border border-amber-100 bg-amber-50 p-4">
      <AlertCircle :size="19" class="mt-0.5 shrink-0 text-amber-600" />
      <p class="text-xs leading-relaxed text-amber-800">
        Este modelo académico fue entrenado con datos sintéticos.
        Sus resultados son estimaciones de apoyo y deben ser revisados
        por personal municipal antes de tomar decisiones.
      </p>
    </div>

  </div>
</template>
