
<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  Upload,
  FileText,
  Trash2,
  RefreshCw,
  Search,
  AlertCircle,
  CheckCircle2,
  Files
} from 'lucide-vue-next'

import {
  obtenerDocumentos,
  subirDocumento,
  eliminarDocumento
} from '../services/documentos'

import { obtenerTramites } from '../services/tramites'

const documentos = ref([])
const tramites = ref([])

const cargando = ref(false)
const subiendo = ref(false)
const error = ref('')
const mensaje = ref('')
const busqueda = ref('')

const nombre = ref('')
const tramiteId = ref('')
const archivo = ref(null)

const documentosFiltrados = computed(() => {
  const termino = busqueda.value.toLowerCase().trim()

  return documentos.value.filter(documento => {
    const tramite = tramites.value.find(
      t => t.id === documento.tramite_id
    )

    const codigo = tramite?.codigo || ''

    return (
      String(documento.nombre || '').toLowerCase().includes(termino) ||
      String(documento.nombre_archivo || '').toLowerCase().includes(termino) ||
      String(codigo).toLowerCase().includes(termino)
    )
  })
})

function obtenerCodigoTramite(documento) {
  const tramite = tramites.value.find(
    t => t.id === documento.tramite_id
  )

  return tramite?.codigo || `Trámite #${documento.tramite_id}`
}

function formatearFecha(fecha) {
  if (!fecha) return 'Sin fecha'

  const fechaObj = new Date(fecha)

  if (Number.isNaN(fechaObj.getTime())) {
    return 'Fecha no disponible'
  }

  return fechaObj.toLocaleDateString('es-PE', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  })
}

function seleccionarArchivo(evento) {
  const seleccionado = evento.target.files?.[0]

  archivo.value = null
  error.value = ''

  if (!seleccionado) return

  if (
    seleccionado.type !== 'application/pdf' &&
    !seleccionado.name.toLowerCase().endsWith('.pdf')
  ) {
    error.value = 'Selecciona un archivo PDF válido.'
    evento.target.value = ''
    return
  }

  if (seleccionado.size > 10 * 1024 * 1024) {
    error.value = 'El archivo supera el límite permitido de 10 MB.'
    evento.target.value = ''
    return
  }

  archivo.value = seleccionado
}

async function cargarDatos() {
  cargando.value = true
  error.value = ''

  try {
    const [listaDocumentos, listaTramites] = await Promise.all([
      obtenerDocumentos(),
      obtenerTramites()
    ])

    documentos.value = listaDocumentos
    tramites.value = listaTramites
  } catch (err) {
    console.error('Error al cargar documentos:', err)
    error.value = 'No se pudieron cargar los documentos.'
  } finally {
    cargando.value = false
  }
}

function limpiarFormulario() {
  nombre.value = ''
  tramiteId.value = ''
  archivo.value = null

  const inputArchivo = document.getElementById('archivo-pdf')

  if (inputArchivo) {
    inputArchivo.value = ''
  }
}

async function guardarDocumento() {
  error.value = ''
  mensaje.value = ''

  if (!nombre.value.trim()) {
    error.value = 'Escribe el nombre del documento.'
    return
  }

  if (!tramiteId.value) {
    error.value = 'Selecciona el trámite asociado.'
    return
  }

  if (!archivo.value) {
    error.value = 'Selecciona un archivo PDF.'
    return
  }

  subiendo.value = true

  try {
    await subirDocumento({
      nombre: nombre.value.trim(),
      tramite_id: Number(tramiteId.value),
      archivo: archivo.value
    })

    mensaje.value = 'Documento registrado correctamente.'

    limpiarFormulario()
    await cargarDatos()
  } catch (err) {
    console.error('Error al subir documento:', err)

    error.value =
      err.response?.data?.detail ||
      'No se pudo subir el documento.'
  } finally {
    subiendo.value = false
  }
}

async function borrarDocumento(documento) {
  const confirmar = window.confirm(
    `¿Deseas eliminar el documento "${documento.nombre}"?`
  )

  if (!confirmar) return

  error.value = ''
  mensaje.value = ''

  try {
    await eliminarDocumento(documento.id)

    mensaje.value = 'Documento eliminado correctamente.'

    await cargarDatos()
  } catch (err) {
    console.error('Error al eliminar documento:', err)

    error.value =
      err.response?.data?.detail ||
      'No se pudo eliminar el documento.'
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
          ADMINISTRACIÓN DOCUMENTAL
        </p>

        <h1 class="mt-1 text-2xl font-bold text-gray-900">
          Gestión de documentos
        </h1>

        <p class="mt-2 text-sm text-gray-500">
          Administra los archivos asociados a los trámites municipales.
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

    <!-- Resumen -->
    <section class="grid grid-cols-1 gap-4 sm:grid-cols-2">
      <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">Documentos registrados</p>
            <h2 class="mt-2 text-3xl font-bold text-gray-900">
              {{ documentos.length }}
            </h2>
          </div>

          <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-700">
            <Files :size="24" />
          </div>
        </div>
      </article>

      <article class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">Trámites con documentos</p>
            <h2 class="mt-2 text-3xl font-bold text-gray-900">
              {{ new Set(documentos.map(d => d.tramite_id)).size }}
            </h2>
          </div>

          <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-indigo-50 text-indigo-700">
            <FileText :size="24" />
          </div>
        </div>
      </article>
    </section>

    <!-- Formulario -->
    <section class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm sm:p-7">
      <div class="mb-6">
        <h2 class="font-bold text-gray-900">
          Adjuntar nuevo documento
        </h2>

        <p class="mt-1 text-xs text-gray-400">
          Completa los datos y selecciona un archivo PDF.
        </p>
      </div>

      <form @submit.prevent="guardarDocumento" class="space-y-5">

        <div class="grid grid-cols-1 gap-5 md:grid-cols-2">

          <div>
            <label class="mb-2 block text-sm font-semibold text-gray-700">
              Nombre del documento
            </label>

            <input
              v-model="nombre"
              type="text"
              maxlength="200"
              placeholder="Ej. Solicitud de licencia"
              class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />
          </div>

          <div>
            <label class="mb-2 block text-sm font-semibold text-gray-700">
              Trámite asociado
            </label>

            <select
              v-model="tramiteId"
              class="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            >
              <option value="">Seleccionar trámite</option>

              <option
                v-for="tramite in tramites"
                :key="tramite.id"
                :value="tramite.id"
              >
                {{ tramite.codigo }} — {{ tramite.asunto }}
              </option>
            </select>
          </div>

        </div>

        <div>
          <label class="mb-2 block text-sm font-semibold text-gray-700">
            Archivo PDF
          </label>

          <label
            for="archivo-pdf"
            class="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-gray-200 bg-gray-50 px-5 py-8 text-center transition hover:border-blue-400 hover:bg-blue-50/50"
          >
            <Upload :size="30" class="text-blue-600" />

            <span class="mt-3 text-sm font-semibold text-gray-700">
              {{ archivo ? archivo.name : 'Seleccionar archivo PDF' }}
            </span>

            <span class="mt-1 text-xs text-gray-400">
              Formato PDF · Máximo 10 MB
            </span>
          </label>

          <input
            id="archivo-pdf"
            type="file"
            accept=".pdf,application/pdf"
            class="hidden"
            @change="seleccionarArchivo"
          />
        </div>

        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="subiendo || tramites.length === 0"
            class="flex items-center justify-center gap-2 rounded-xl bg-blue-700 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-blue-100 transition hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Upload :size="17" />
            {{ subiendo ? 'Subiendo documento...' : 'Guardar documento' }}
          </button>
        </div>

        <p
          v-if="tramites.length === 0 && !cargando"
          class="text-right text-xs text-amber-600"
        >
          Primero debes registrar un trámite para adjuntar documentos.
        </p>
      </form>
    </section>

    <!-- Tabla -->
    <section class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">

      <div class="flex flex-col justify-between gap-4 border-b border-gray-100 p-5 sm:flex-row sm:items-center">
        <div>
          <h2 class="font-bold text-gray-900">
            Documentos registrados
          </h2>

          <p class="mt-1 text-xs text-gray-400">
            Archivos almacenados en el sistema municipal.
          </p>
        </div>

        <div class="flex items-center gap-2 rounded-xl border border-gray-200 px-3 py-2">
          <Search :size="16" class="text-gray-400" />

          <input
            v-model="busqueda"
            type="text"
            placeholder="Buscar documento..."
            class="w-44 text-xs outline-none"
          />
        </div>
      </div>

      <div v-if="cargando" class="p-10 text-center text-sm text-gray-400">
        Cargando documentos...
      </div>

      <div v-else-if="documentosFiltrados.length === 0" class="p-12 text-center">
        <FileText :size="38" class="mx-auto text-gray-300" />

        <p class="mt-3 text-sm font-semibold text-gray-600">
          No hay documentos registrados
        </p>

        <p class="mt-1 text-xs text-gray-400">
          Los documentos que adjuntes aparecerán aquí.
        </p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full min-w-[700px] text-left">
          <thead class="bg-gray-50 text-[11px] uppercase tracking-wider text-gray-400">
            <tr>
              <th class="px-6 py-4">Documento</th>
              <th class="px-6 py-4">Archivo</th>
              <th class="px-6 py-4">Trámite asociado</th>
              <th class="px-6 py-4">Fecha de subida</th>
              <th class="px-6 py-4 text-right">Acciones</th>
            </tr>
          </thead>

          <tbody class="divide-y divide-gray-50">
            <tr
              v-for="documento in documentosFiltrados"
              :key="documento.id"
              class="transition hover:bg-gray-50/70"
            >
              <td class="px-6 py-4">
                <div class="flex items-center gap-3">
                  <div class="flex h-10 w-10 items-center justify-center rounded-xl bg-red-50 text-red-600">
                    <FileText :size="20" />
                  </div>

                  <span class="text-sm font-semibold text-gray-800">
                    {{ documento.nombre }}
                  </span>
                </div>
              </td>

              <td class="px-6 py-4 text-xs text-gray-500">
                {{ documento.nombre_archivo }}
              </td>

              <td class="px-6 py-4">
                <span class="rounded-lg bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-700">
                  {{ obtenerCodigoTramite(documento) }}
                </span>
              </td>

              <td class="px-6 py-4 text-xs text-gray-500">
                {{ formatearFecha(documento.fecha_subida) }}
              </td>

              <td class="px-6 py-4 text-right">
                <button
                  @click="borrarDocumento(documento)"
                  title="Eliminar documento"
                  class="rounded-lg p-2 text-gray-400 transition hover:bg-red-50 hover:text-red-600"
                >
                  <Trash2 :size="17" />
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="border-t border-gray-100 px-6 py-4">
        <p class="text-xs text-gray-400">
          Mostrando {{ documentosFiltrados.length }}
          de {{ documentos.length }} documentos.
        </p>
      </div>
    </section>

  </div>
</template>
