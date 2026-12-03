
<script setup>
import { ref, computed } from 'vue'
import {
  FileUser,
  Upload,
  FileText,
  X,
  Search,
  BrainCircuit,
  CheckCircle2,
  AlertCircle,
  Award,
  Sparkles,
  RefreshCw,
  Eye,
  Users,
  BriefcaseBusiness,
} from 'lucide-vue-next'

import { analizarCurriculos } from '../services/cv'

const perfil = ref('')
const archivos = ref([])
const resultados = ref([])
const cargando = ref(false)
const error = ref('')
const mensaje = ref('')
const analisisRealizado = ref(false)
const metodo = ref('')
const advertencia = ref('')

const inputArchivo = ref(null)
const candidatoSeleccionado = ref(null)

const totalArchivos = computed(() => archivos.value.length)

const promedio = computed(() => {
  if (!resultados.value.length) return 0

  const total = resultados.value.reduce(
    (suma, candidato) => suma + candidato.puntaje,
    0
  )

  return (total / resultados.value.length).toFixed(1)
})

const mejorPuntaje = computed(() => {
  if (!resultados.value.length) return 0
  return resultados.value[0].puntaje
})

const habilidadesFrecuentes = computed(() => {
  const conteo = {}

  resultados.value.forEach((candidato) => {
    candidato.habilidades_detectadas.forEach((habilidad) => {
      conteo[habilidad] = (conteo[habilidad] || 0) + 1
    })
  })

  return Object.entries(conteo)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
})

function abrirSelector() {
  inputArchivo.value?.click()
}

function agregarArchivos(evento) {
  const seleccionados = Array.from(evento.target.files || [])
  error.value = ''
  mensaje.value = ''

  for (const archivo of seleccionados) {
    if (!archivo.name.toLowerCase().endsWith('.pdf')) {
      error.value = `${archivo.name}: solamente se permiten archivos PDF.`
      continue
    }

    if (archivo.size > 10 * 1024 * 1024) {
      error.value = `${archivo.name}: supera el límite de 10 MB.`
      continue
    }

    const duplicado = archivos.value.some(
      (existente) =>
        existente.name === archivo.name &&
        existente.size === archivo.size
    )

    if (!duplicado && archivos.value.length < 10) {
      archivos.value.push(archivo)
    }
  }

  if (archivos.value.length >= 10) {
    mensaje.value = 'Se alcanzó el máximo de 10 currículos.'
  }

  evento.target.value = ''
}

function eliminarArchivo(indice) {
  archivos.value.splice(indice, 1)
}

function limpiarAnalisis() {
  resultados.value = []
  analisisRealizado.value = false
  candidatoSeleccionado.value = null
  metodo.value = ''
  advertencia.value = ''
}

async function ejecutarAnalisis() {
  error.value = ''
  mensaje.value = ''

  if (perfil.value.trim().length < 10) {
    error.value = 'Describe el perfil laboral con al menos 10 caracteres.'
    return
  }

  if (!archivos.value.length) {
    error.value = 'Debes adjuntar al menos un currículum PDF.'
    return
  }

  cargando.value = true
  limpiarAnalisis()

  try {
    const respuesta = await analizarCurriculos({
      perfil: perfil.value,
      archivos: archivos.value,
    })

    resultados.value = respuesta.resultados || []
    metodo.value = respuesta.metodo || ''
    advertencia.value = respuesta.advertencia || ''
    analisisRealizado.value = true

    mensaje.value = `Se analizaron ${respuesta.total_analizados} currículos correctamente.`
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      'No se pudo completar el análisis. Verifica la conexión con el backend.'
  } finally {
    cargando.value = false
  }
}

function nivelColor(nivel) {
  if (nivel === 'Alta compatibilidad') {
    return 'bg-green-50 text-green-700'
  }

  if (nivel === 'Compatibilidad media') {
    return 'bg-amber-50 text-amber-700'
  }

  return 'bg-red-50 text-red-700'
}

function seleccionarCandidato(candidato) {
  candidatoSeleccionado.value =
    candidatoSeleccionado.value?.nombre_archivo === candidato.nombre_archivo
      ? null
      : candidato
}
</script>

<template>
  <section class="space-y-6">
    <header>
      <div class="mb-2 flex items-center gap-2 text-sm font-medium text-violet-600">
        <BrainCircuit :size="18" />
        Inteligencia artificial aplicada
      </div>

      <h1 class="text-2xl font-bold text-slate-800">
        Selección de CV
      </h1>

      <p class="mt-1 text-sm text-slate-500">
        Analiza currículos y compara su contenido con el perfil laboral requerido.
      </p>
    </header>

    <div class="grid gap-4 sm:grid-cols-3">
      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-500">CV cargados</p>
            <p class="mt-2 text-3xl font-bold text-slate-800">
              {{ totalArchivos }}
            </p>
          </div>
          <div class="rounded-xl bg-blue-50 p-3 text-blue-600">
            <FileUser :size="23" />
          </div>
        </div>
      </div>

      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-500">CV analizados</p>
            <p class="mt-2 text-3xl font-bold text-slate-800">
              {{ resultados.length }}
            </p>
          </div>
          <div class="rounded-xl bg-violet-50 p-3 text-violet-600">
            <Users :size="23" />
          </div>
        </div>
      </div>

      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-500">Mejor similitud</p>
            <p class="mt-2 text-3xl font-bold text-slate-800">
              {{ mejorPuntaje }}%
            </p>
          </div>
          <div class="rounded-xl bg-amber-50 p-3 text-amber-600">
            <Award :size="23" />
          </div>
        </div>
      </div>
    </div>

    <div
      v-if="mensaje"
      class="flex items-center gap-2 rounded-xl border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700"
    >
      <CheckCircle2 :size="18" />
      {{ mensaje }}
    </div>

    <div
      v-if="error"
      class="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
    >
      <AlertCircle :size="18" />
      {{ error }}
    </div>

    <div class="grid gap-6 xl:grid-cols-2">
      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div class="mb-5 flex items-center gap-3">
          <div class="rounded-xl bg-violet-50 p-3 text-violet-600">
            <BriefcaseBusiness :size="22" />
          </div>
          <div>
            <h2 class="font-bold text-slate-800">Perfil laboral requerido</h2>
            <p class="text-xs text-slate-500">
              Define los conocimientos y requisitos del puesto.
            </p>
          </div>
        </div>

        <label class="mb-2 block text-sm font-semibold text-slate-700">
          Descripción del perfil
        </label>

        <textarea
          v-model="perfil"
          rows="6"
          maxlength="3000"
          placeholder="Ejemplo: Profesional de Ingeniería de Software con conocimientos en Python, bases de datos PostgreSQL, FastAPI, desarrollo de aplicaciones web, análisis de datos y trabajo en equipo..."
          class="w-full resize-y rounded-xl border border-slate-200 p-4 text-sm leading-6 outline-none transition focus:border-violet-500 focus:ring-2 focus:ring-violet-100"
        ></textarea>

        <div class="mt-2 flex justify-between text-xs text-slate-400">
          <span>Describe los requisitos del puesto.</span>
          <span>{{ perfil.length }}/3000</span>
        </div>
      </div>

      <div class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div class="mb-5 flex items-center gap-3">
          <div class="rounded-xl bg-blue-50 p-3 text-blue-600">
            <Upload :size="22" />
          </div>
          <div>
            <h2 class="font-bold text-slate-800">Carga de currículos</h2>
            <p class="text-xs text-slate-500">
              Adjunta hasta 10 documentos PDF.
            </p>
          </div>
        </div>

        <input
          ref="inputArchivo"
          type="file"
          accept=".pdf,application/pdf"
          multiple
          class="hidden"
          @change="agregarArchivos"
        />

        <button
          type="button"
          @click="abrirSelector"
          class="flex w-full flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-200 px-5 py-8 text-center transition hover:border-violet-400 hover:bg-violet-50/40"
        >
          <div class="mb-3 rounded-full bg-violet-50 p-3 text-violet-600">
            <Upload :size="25" />
          </div>
          <span class="text-sm font-semibold text-slate-700">
            Seleccionar currículos PDF
          </span>
          <span class="mt-1 text-xs text-slate-400">
            Máximo 10 MB por archivo
          </span>
        </button>

        <div v-if="archivos.length" class="mt-4 space-y-2">
          <div
            v-for="(archivo, indice) in archivos"
            :key="`${archivo.name}-${archivo.size}`"
            class="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 p-3"
          >
            <div class="flex min-w-0 items-center gap-3">
              <FileText :size="20" class="shrink-0 text-red-500" />
              <div class="min-w-0">
                <p class="truncate text-sm font-medium text-slate-700">
                  {{ archivo.name }}
                </p>
                <p class="text-xs text-slate-400">
                  {{ (archivo.size / 1024).toFixed(1) }} KB
                </p>
              </div>
            </div>

            <button
              type="button"
              @click="eliminarArchivo(indice)"
              class="rounded-lg p-2 text-red-500 hover:bg-red-50"
              title="Quitar archivo"
            >
              <X :size="17" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <div class="flex flex-col justify-between gap-3 rounded-2xl border border-violet-100 bg-violet-50/60 p-5 sm:flex-row sm:items-center">
      <div class="flex items-start gap-3">
        <Sparkles :size="21" class="mt-0.5 shrink-0 text-violet-600" />
        <div>
          <p class="font-semibold text-slate-800">Análisis de compatibilidad</p>
          <p class="mt-1 text-xs leading-5 text-slate-500">
            Se utilizará TF-IDF y similitud de coseno para comparar los textos.
            El resultado es orientativo y requiere revisión humana.
          </p>
        </div>
      </div>

      <button
        @click="ejecutarAnalisis"
        :disabled="cargando"
        class="flex shrink-0 items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-violet-700 disabled:cursor-not-allowed disabled:opacity-60"
      >
        <RefreshCw v-if="cargando" :size="18" class="animate-spin" />
        <BrainCircuit v-else :size="18" />
        {{ cargando ? 'Analizando...' : 'Analizar currículos' }}
      </button>
    </div>

    <template v-if="analisisRealizado">
      <div class="grid gap-4 sm:grid-cols-2">
        <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p class="text-sm text-slate-500">Compatibilidad promedio</p>
          <p class="mt-2 text-3xl font-bold text-slate-800">{{ promedio }}%</p>
        </div>
        <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p class="text-sm text-slate-500">Método utilizado</p>
          <p class="mt-2 text-lg font-bold text-violet-700">{{ metodo }}</p>
        </div>
      </div>

      <div class="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div class="border-b border-slate-100 p-5">
          <h2 class="font-bold text-slate-800">Resultados del análisis</h2>
          <p class="mt-1 text-sm text-slate-500">
            Currículos ordenados por similitud textual con el perfil.
          </p>
        </div>

        <div v-if="!resultados.length" class="p-8 text-center text-sm text-slate-500">
          No se obtuvieron resultados.
        </div>

        <div v-else class="overflow-x-auto">
          <table class="w-full min-w-[700px] text-left text-sm">
            <thead class="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th class="px-5 py-4">Documento</th>
                <th class="px-5 py-4">Similitud</th>
                <th class="px-5 py-4">Compatibilidad</th>
                <th class="px-5 py-4 text-right">Detalle</th>
              </tr>
            </thead>

            <tbody class="divide-y divide-slate-100">
              <tr
                v-for="(candidato, indice) in resultados"
                :key="`${candidato.nombre_archivo}-${indice}`"
                class="hover:bg-slate-50"
              >
                <td class="px-5 py-4">
                  <div class="flex items-center gap-3">
                    <FileText :size="20" class="shrink-0 text-red-500" />
                    <span class="font-medium text-slate-700">
                      {{ candidato.nombre_archivo }}
                    </span>
                  </div>
                </td>

                <td class="px-5 py-4">
                  <div class="flex items-center gap-3">
                    <div class="h-2 w-24 overflow-hidden rounded-full bg-slate-100">
                      <div
                        class="h-full rounded-full bg-violet-500"
                        :style="{ width: `${candidato.puntaje}%` }"
                      ></div>
                    </div>
                    <span class="font-bold text-slate-800">
                      {{ candidato.puntaje }}%
                    </span>
                  </div>
                </td>

                <td class="px-5 py-4">
                  <span
                    class="rounded-full px-3 py-1.5 text-xs font-semibold"
                    :class="nivelColor(candidato.nivel)"
                  >
                    {{ candidato.nivel }}
                  </span>
                </td>

                <td class="px-5 py-4 text-right">
                  <button
                    @click="seleccionarCandidato(candidato)"
                    class="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-semibold text-violet-700 hover:bg-violet-50"
                  >
                    <Eye :size="16" />
                    {{ candidatoSeleccionado?.nombre_archivo === candidato.nombre_archivo ? 'Cerrar' : 'Ver detalle' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div
        v-if="candidatoSeleccionado"
        class="rounded-2xl border border-violet-100 bg-white p-6 shadow-sm"
      >
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p class="text-xs font-semibold uppercase text-violet-600">
              Detalle del análisis
            </p>
            <h3 class="mt-1 font-bold text-slate-800">
              {{ candidatoSeleccionado.nombre_archivo }}
            </h3>
          </div>
          <span class="rounded-full bg-violet-50 px-3 py-1.5 text-sm font-bold text-violet-700">
            {{ candidatoSeleccionado.puntaje }}%
          </span>
        </div>

        <div class="mt-5">
          <p class="mb-3 text-sm font-semibold text-slate-700">
            Habilidades detectadas
          </p>

          <div
            v-if="candidatoSeleccionado.habilidades_detectadas.length"
            class="flex flex-wrap gap-2"
          >
            <span
              v-for="habilidad in candidatoSeleccionado.habilidades_detectadas"
              :key="habilidad"
              class="rounded-full bg-blue-50 px-3 py-1.5 text-xs font-medium text-blue-700"
            >
              {{ habilidad }}
            </span>
          </div>

          <p v-else class="text-sm text-slate-400">
            No se detectaron habilidades del catálogo actual.
          </p>

          <p class="mt-4 text-xs text-slate-500">
            Texto extraído: {{ candidatoSeleccionado.caracteres_extraidos }} caracteres.
          </p>
        </div>
      </div>

      <div
        v-if="habilidadesFrecuentes.length"
        class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <h3 class="font-bold text-slate-800">Habilidades frecuentes detectadas</h3>
        <p class="mt-1 text-sm text-slate-500">
          Conteo de coincidencias entre los currículos analizados.
        </p>

        <div class="mt-4 flex flex-wrap gap-2">
          <span
            v-for="[habilidad, cantidad] in habilidadesFrecuentes"
            :key="habilidad"
            class="rounded-xl bg-slate-100 px-3 py-2 text-sm text-slate-700"
          >
            {{ habilidad }}
            <strong class="ml-1 text-violet-700">{{ cantidad }}</strong>
          </span>
        </div>
      </div>

      <div class="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm leading-6 text-amber-800">
        <strong>Consideración importante:</strong>
        {{ advertencia }}
        Los resultados no deben utilizarse como decisión automática de contratación.
      </div>
    </template>
  </section>
</template>
