
<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  BarChart3,
  Users,
  ClipboardList,
  Files,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  TrendingUp
} from 'lucide-vue-next'

import { obtenerCiudadanos } from '../services/ciudadanos'
import { obtenerTramites } from '../services/tramites'
import { obtenerDocumentos } from '../services/documentos'

const ciudadanos = ref([])
const tramites = ref([])
const documentos = ref([])

const cargando = ref(false)
const error = ref('')
const fechaActualizacion = ref(null)

const totalCiudadanos = computed(() => ciudadanos.value.length)
const totalTramites = computed(() => tramites.value.length)
const totalDocumentos = computed(() => documentos.value.length)

function normalizar(valor) {
  return String(valor || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
}

const estadosResumen = computed(() => {
  const estados = [
    { nombre: 'Pendiente', clave: 'pendiente', color: '#F59E0B' },
    { nombre: 'En proceso', clave: 'en proceso', color: '#3B82F6' },
    { nombre: 'Completado', clave: 'completado', color: '#10B981' }
  ]

  return estados.map(estado => {
    const cantidad = tramites.value.filter(t => {
      const valor = normalizar(t.estado)
      return valor === estado.clave ||
        (estado.clave === 'completado' && valor === 'completada')
    }).length

    return {
      ...estado,
      cantidad,
      porcentaje: totalTramites.value
        ? (cantidad / totalTramites.value) * 100
        : 0
    }
  })
})

const prioridadesResumen = computed(() => {
  const prioridades = [
    { nombre: 'Crítica', clave: 'critica', color: '#EF4444' },
    { nombre: 'Alta', clave: 'alta', color: '#F59E0B' },
    { nombre: 'Normal', clave: 'normal', color: '#10B981' }
  ]

  return prioridades.map(prioridad => {
    const cantidad = tramites.value.filter(
      t => normalizar(t.prioridad) === prioridad.clave
    ).length

    return {
      ...prioridad,
      cantidad,
      porcentaje: totalTramites.value
        ? (cantidad / totalTramites.value) * 100
        : 0
    }
  })
})

const documentosPorTramite = computed(() => {
  const conDocumentos = new Set(
    documentos.value.map(d => d.tramite_id)
  )

  return conDocumentos.size
})

const documentosSinDuplicados = computed(() =>
  documentos.value.length
)

const tramitesSinDocumentos = computed(() => {
  const conDocumentos = new Set(
    documentos.value.map(d => d.tramite_id)
  )

  return tramites.value.filter(
    t => !conDocumentos.has(t.id)
  ).length
})

const actividadMensual = computed(() => {
  const meses = []

  for (let i = 5; i >= 0; i--) {
    const fecha = new Date()
    fecha.setDate(1)
    fecha.setMonth(fecha.getMonth() - i)

    const anio = fecha.getFullYear()
    const mes = fecha.getMonth()

    const cantidad = tramites.value.filter(t => {
      if (!t.fecha_registro) return false

      const fechaTramite = new Date(t.fecha_registro)

      return !Number.isNaN(fechaTramite.getTime()) &&
        fechaTramite.getFullYear() === anio &&
        fechaTramite.getMonth() === mes
    }).length

    meses.push({
      nombre: fecha.toLocaleDateString('es-PE', { month: 'short' }),
      cantidad
    })
  }

  return meses
})

const maximoMensual = computed(() =>
  Math.max(1, ...actividadMensual.value.map(m => m.cantidad))
)

async function cargarReportes() {
  cargando.value = true
  error.value = ''

  try {
    const [
      listaCiudadanos,
      listaTramites,
      listaDocumentos
    ] = await Promise.all([
      obtenerCiudadanos(),
      obtenerTramites(),
      obtenerDocumentos()
    ])

    ciudadanos.value = listaCiudadanos
    tramites.value = listaTramites
    documentos.value = listaDocumentos

    fechaActualizacion.value = new Date()
  } catch (err) {
    console.error('Error al cargar reportes:', err)
    error.value = 'No se pudieron cargar todos los datos de los reportes.'
  } finally {
    cargando.value = false
  }
}

function formatearFecha(fecha) {
  if (!fecha) return 'No disponible'

  return fecha.toLocaleString('es-PE', {
    dateStyle: 'short',
    timeStyle: 'short'
  })
}

function exportarPDF() {
  window.print()
}

onMounted(cargarReportes)
</script>

<template>
  <div class="reportes-print-area space-y-7">

    <!-- Encabezado -->
    <section class="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
      <div>
        <p class="text-sm font-medium text-blue-700">
          ANÁLISIS DE GESTIÓN MUNICIPAL
        </p>

        <h1 class="mt-1 text-2xl font-bold text-gray-900">
          Reportes y estadísticas
        </h1>

        <p class="mt-2 text-sm text-gray-500">
          Consulta los indicadores generales del sistema MunIA.
        </p>
      </div>

      <div class="flex flex-wrap gap-2 no-print">
        <button
            @click="exportarPDF"
            class="flex items-center justify-center gap-2 rounded-xl bg-blue-700 px-4 py-3 text-sm font-semibold text-white hover:bg-blue-800"
        >
            <Files :size="17" />
            Exportar PDF
        </button>

        <button
            @click="cargarReportes"
            :disabled="cargando"
            class="flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm font-semibold text-gray-600 hover:bg-gray-50 disabled:opacity-50"
        >
            <RefreshCw :size="17" />
            Actualizar reportes
        </button>
        </div>
    </section>

    <!-- Error -->
    <div
      v-if="error"
      class="flex items-center gap-2 rounded-xl border border-red-100 bg-red-50 p-4 text-sm text-red-700"
    >
      <AlertCircle :size="18" />
      {{ error }}
    </div>

    <!-- Carga -->
    <div
      v-if="cargando && !fechaActualizacion"
      class="rounded-2xl border border-gray-100 bg-white p-12 text-center text-sm text-gray-400"
    >
      Cargando estadísticas...
    </div>

    <template v-else>

      <!-- Indicadores principales -->
      <section class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">

        <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">Ciudadanos registrados</p>
              <h2 class="mt-2 text-3xl font-bold text-gray-900">
                {{ totalCiudadanos }}
              </h2>
            </div>

            <div class="rounded-xl bg-blue-50 p-3 text-blue-700">
              <Users :size="24" />
            </div>
          </div>
        </article>

        <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">Trámites registrados</p>
              <h2 class="mt-2 text-3xl font-bold text-gray-900">
                {{ totalTramites }}
              </h2>
            </div>

            <div class="rounded-xl bg-indigo-50 p-3 text-indigo-700">
              <ClipboardList :size="24" />
            </div>
          </div>
        </article>

        <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">Documentos registrados</p>
              <h2 class="mt-2 text-3xl font-bold text-gray-900">
                {{ totalDocumentos }}
              </h2>
            </div>

            <div class="rounded-xl bg-green-50 p-3 text-green-700">
              <Files :size="24" />
            </div>
          </div>
        </article>

      </section>

      <!-- Gráficos -->
      <section class="grid grid-cols-1 gap-5 xl:grid-cols-2">

        <!-- Estados -->
        <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <div class="flex items-center gap-3">
            <div class="rounded-xl bg-blue-50 p-3 text-blue-700">
              <BarChart3 :size="22" />
            </div>

            <div>
              <h2 class="font-bold text-gray-900">
                Trámites por estado
              </h2>
              <p class="text-xs text-gray-400">
                Distribución de los registros actuales.
              </p>
            </div>
          </div>

          <div class="mt-7 space-y-6">
            <div
              v-for="estado in estadosResumen"
              :key="estado.clave"
            >
              <div class="mb-2 flex items-center justify-between">
                <span class="text-sm font-medium text-gray-600">
                  {{ estado.nombre }}
                </span>

                <span class="text-sm font-bold text-gray-800">
                  {{ estado.cantidad }}
                </span>
              </div>

              <div class="h-3 overflow-hidden rounded-full bg-gray-100">
                <div
                  class="h-full rounded-full transition-all duration-500"
                  :style="{
                    width: `${estado.porcentaje}%`,
                    backgroundColor: estado.color
                  }"
                ></div>
              </div>

              <p class="mt-1 text-right text-xs text-gray-400">
                {{ estado.porcentaje.toFixed(1) }}%
              </p>
            </div>
          </div>
        </article>

        <!-- Prioridades -->
        <article class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
          <div class="flex items-center gap-3">
            <div class="rounded-xl bg-purple-50 p-3 text-purple-700">
              <TrendingUp :size="22" />
            </div>

            <div>
              <h2 class="font-bold text-gray-900">
                Trámites por prioridad
              </h2>
              <p class="text-xs text-gray-400">
                Clasificación registrada en el sistema.
              </p>
            </div>
          </div>

          <div class="mt-7 space-y-6">
            <div
              v-for="prioridad in prioridadesResumen"
              :key="prioridad.clave"
            >
              <div class="mb-2 flex items-center justify-between">
                <span class="text-sm font-medium text-gray-600">
                  {{ prioridad.nombre }}
                </span>

                <span class="text-sm font-bold text-gray-800">
                  {{ prioridad.cantidad }}
                </span>
              </div>

              <div class="h-3 overflow-hidden rounded-full bg-gray-100">
                <div
                  class="h-full rounded-full transition-all duration-500"
                  :style="{
                    width: `${prioridad.porcentaje}%`,
                    backgroundColor: prioridad.color
                  }"
                ></div>
              </div>

              <p class="mt-1 text-right text-xs text-gray-400">
                {{ prioridad.porcentaje.toFixed(1) }}%
              </p>
            </div>
          </div>
        </article>

      </section>

      <!-- Actividad mensual -->
      <section class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
        <div class="flex items-center gap-3">
          <div class="rounded-xl bg-indigo-50 p-3 text-indigo-700">
            <BarChart3 :size="22" />
          </div>

          <div>
            <h2 class="font-bold text-gray-900">
              Actividad mensual
            </h2>
            <p class="text-xs text-gray-400">
              Trámites registrados durante los últimos seis meses.
            </p>
          </div>
        </div>

        <div class="mt-8 flex h-52 items-end justify-around gap-3 border-b border-gray-100 pb-2">
          <div
            v-for="mes in actividadMensual"
            :key="mes.nombre"
            class="flex h-full flex-1 flex-col items-center justify-end gap-2"
          >
            <span class="text-xs font-semibold text-gray-600">
              {{ mes.cantidad }}
            </span>

            <div class="flex h-full w-full items-end justify-center">
              <div
                class="w-full max-w-12 rounded-t-lg bg-blue-600 transition-all duration-500"
                :style="{
                  height: `${Math.max(
                    mes.cantidad > 0 ? 5 : 0,
                    (mes.cantidad / maximoMensual) * 100
                  )}%`
                }"
              ></div>
            </div>

            <span class="text-xs capitalize text-gray-400">
              {{ mes.nombre }}
            </span>
          </div>
        </div>

        <p class="mt-3 text-xs text-gray-400">
          El gráfico utiliza las fechas de registro disponibles en la base de datos.
        </p>
      </section>

      <!-- Resumen documental -->
      <section class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
        <div class="flex items-center gap-3">
          <div class="rounded-xl bg-green-50 p-3 text-green-700">
            <Files :size="22" />
          </div>

          <div>
            <h2 class="font-bold text-gray-900">
              Resumen documental
            </h2>
            <p class="text-xs text-gray-400">
              Relación entre trámites y documentos almacenados.
            </p>
          </div>
        </div>

        <div class="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-3">
          <div class="rounded-xl bg-gray-50 p-4">
            <p class="text-xs text-gray-500">Documentos registrados</p>
            <p class="mt-2 text-2xl font-bold text-gray-900">
              {{ documentosSinDuplicados }}
            </p>
          </div>

          <div class="rounded-xl bg-gray-50 p-4">
            <p class="text-xs text-gray-500">Trámites con documentos</p>
            <p class="mt-2 text-2xl font-bold text-green-700">
              {{ documentosPorTramite }}
            </p>
          </div>

          <div class="rounded-xl bg-gray-50 p-4">
            <p class="text-xs text-gray-500">Trámites sin documentos</p>
            <p class="mt-2 text-2xl font-bold text-amber-600">
              {{ tramitesSinDocumentos }}
            </p>
          </div>
        </div>
      </section>

      <!-- Nota de actualización -->
      <div class="flex items-start gap-3 rounded-xl border border-blue-100 bg-blue-50 p-4">
        <CheckCircle2 :size="19" class="mt-0.5 shrink-0 text-blue-700" />

        <div>
          <p class="text-sm font-semibold text-blue-900">
            Información obtenida del sistema
          </p>

          <p class="mt-1 text-xs text-blue-700">
            Los indicadores se calculan a partir de los registros recuperados
            desde PostgreSQL mediante la API de MunIA.
          </p>

          <p
            v-if="fechaActualizacion"
            class="mt-2 text-xs text-blue-600"
          >
            Última actualización: {{ formatearFecha(fechaActualizacion) }}
          </p>
        </div>
      </div>

    </template>
  </div>
</template>
<style>
@page {
  size: A4;
  margin: 14mm;
}

@media print {
  body * {
    visibility: hidden !important;
  }

  .reportes-print-area,
  .reportes-print-area * {
    visibility: visible !important;
  }

  .reportes-print-area {
    position: absolute !important;
    top: 0 !important;
    left: 0 !important;
    width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
    background: white !important;
    color: #111827 !important;
  }

  .no-print {
    display: none !important;
  }

  .reportes-print-area article {
    break-inside: avoid;
    box-shadow: none !important;
  }

  .reportes-print-area section {
    break-inside: avoid;
  }

  .reportes-print-area {
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
}
</style>