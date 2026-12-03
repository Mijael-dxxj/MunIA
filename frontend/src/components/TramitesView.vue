
<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  obtenerTramites,
  registrarTramite,
  actualizarTramite,
  eliminarTramite,
  clasificarTramite
} from '../services/tramites'
import { obtenerCiudadanos } from '../services/ciudadanos'

import {
  Plus,
  Search,
  Pencil,
  Trash2,
  BrainCircuit,
  RefreshCw,
  X,
  ClipboardList,
  AlertCircle
} from 'lucide-vue-next'

const tramites = ref([])
const ciudadanos = ref([])
const cargando = ref(false)
const guardando = ref(false)
const error = ref('')
const mensaje = ref('')
const busqueda = ref('')
const editando = ref(false)

const formulario = ref({
  codigo: '',
  asunto: '',
  tipo: '',
  descripcion: '',
  estado: 'pendiente',
  prioridad: 'normal',
  ciudadano_id: '',
  urgente: false,
  documentos_completos: false,
  tipo_critico: false
})

const totalTramites = computed(() => tramites.value.length)

const tramitesFiltrados = computed(() => {
  const termino = busqueda.value.toLowerCase().trim()

  return tramites.value.filter(t => {
    const ciudadano = obtenerNombreCiudadano(t)

    return (
      String(t.codigo).toLowerCase().includes(termino) ||
      String(t.asunto).toLowerCase().includes(termino) ||
      String(t.tipo).toLowerCase().includes(termino) ||
      ciudadano.toLowerCase().includes(termino)
    )
  })
})

function obtenerNombreCiudadano(tramite) {
  const ciudadano = ciudadanos.value.find(
    c => c.id === tramite.ciudadano_id
  )

  return ciudadano
    ? `${ciudadano.nombres} ${ciudadano.apellidos}`
    : 'No encontrado'
}

function limpiarFormulario() {
  formulario.value = {
    codigo: '',
    asunto: '',
    tipo: '',
    descripcion: '',
    estado: 'pendiente',
    prioridad: 'normal',
    ciudadano_id: '',
    urgente: false,
    documentos_completos: false,
    tipo_critico: false
  }

  editando.value = false
}

async function cargarDatos() {
  cargando.value = true
  error.value = ''

  try {
    const [listaTramites, listaCiudadanos] = await Promise.all([
      obtenerTramites(),
      obtenerCiudadanos()
    ])

    tramites.value = listaTramites
    ciudadanos.value = listaCiudadanos
  } catch (err) {
    console.error(err)
    error.value = 'No se pudieron cargar los trámites o ciudadanos.'
  } finally {
    cargando.value = false
  }
}

async function guardarTramite() {
  error.value = ''
  mensaje.value = ''

  if (!formulario.value.ciudadano_id) {
    error.value = 'Selecciona un ciudadano para el trámite.'
    return
  }

  guardando.value = true

  try {
    const datos = {
      ...formulario.value,
      ciudadano_id: Number(formulario.value.ciudadano_id)
    }

    if (editando.value) {
      await actualizarTramite(editando.value, datos)
      mensaje.value = 'Trámite actualizado correctamente.'
    } else {
      await registrarTramite(datos)
      mensaje.value = 'Trámite registrado correctamente.'
    }

    limpiarFormulario()
    await cargarDatos()
  } catch (err) {
    console.error(err)
    error.value = err.response?.data?.detail ||
      'No se pudo guardar el trámite. Verifica los datos.'
  } finally {
    guardando.value = false
  }
}

function editarTramite(tramite) {
  formulario.value = {
    codigo: tramite.codigo,
    asunto: tramite.asunto,
    tipo: tramite.tipo,
    descripcion: tramite.descripcion || '',
    estado: tramite.estado,
    prioridad: tramite.prioridad,
    ciudadano_id: tramite.ciudadano_id,
    urgente: tramite.urgente ?? false,
    documentos_completos: tramite.documentos_completos ?? false,
    tipo_critico: tramite.tipo_critico ?? false
  }

  editando.value = tramite.id
  mensaje.value = ''
  error.value = ''
}

async function borrarTramite(id) {
  const confirmar = window.confirm(
    '¿Estás seguro de eliminar este trámite?'
  )

  if (!confirmar) return

  try {
    await eliminarTramite(id)
    mensaje.value = 'Trámite eliminado correctamente.'
    await cargarDatos()
  } catch (err) {
    console.error(err)
    error.value = err.response?.data?.detail ||
      'No se pudo eliminar el trámite.'
  }
}

async function ejecutarMachineLearning(id) {
  error.value = ''
  mensaje.value = ''

  try {
    const resultado = await clasificarTramite(id)

    mensaje.value =
      `Clasificación realizada: ${resultado.prioridad || resultado.resultado?.prioridad || 'Revisa la respuesta'}.`

    await cargarDatos()
  } catch (err) {
    console.error(err)
    error.value = err.response?.data?.detail ||
      'No se pudo clasificar el trámite mediante Machine Learning.'
  }
}

function formatoFecha(fecha) {
  if (!fecha) return 'Sin fecha'

  return new Date(fecha).toLocaleDateString('es-PE')
}

function clasePrioridad(prioridad) {
  const valor = String(prioridad).toLowerCase()

  if (valor === 'critica' || valor === 'crítica') {
    return 'bg-red-50 text-red-700'
  }

  if (valor === 'alta') {
    return 'bg-orange-50 text-orange-700'
  }

  return 'bg-gray-100 text-gray-600'
}

onMounted(cargarDatos)
</script>

<template>
  <div class="space-y-6">

    <!-- Encabezado -->
    <section class="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
      <div>
        <p class="text-sm font-medium text-blue-700">GESTIÓN MUNICIPAL</p>
        <h1 class="mt-1 text-2xl font-bold text-gray-900">
          Gestión de trámites
        </h1>
        <p class="mt-2 text-sm text-gray-500">
          Registra, consulta y administra las solicitudes municipales.
        </p>
      </div>

      <button
        @click="limpiarFormulario"
        class="flex items-center justify-center gap-2 rounded-xl
        bg-blue-700 px-5 py-3 text-sm font-semibold text-white
        shadow-lg shadow-blue-100 hover:bg-blue-800"
      >
        <Plus :size="18" />
        Nuevo trámite
      </button>
    </section>

    <!-- Mensajes -->
    <div
      v-if="error"
      class="flex items-center gap-2 rounded-xl bg-red-50 p-4 text-sm text-red-700"
    >
      <AlertCircle :size="18" />
      {{ error }}
    </div>

    <div
      v-if="mensaje"
      class="rounded-xl bg-green-50 p-4 text-sm text-green-700"
    >
      {{ mensaje }}
    </div>

    <!-- Formulario -->
    <section class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
      <div class="mb-5 flex items-center justify-between">
        <div>
          <h2 class="font-bold text-gray-900">
            {{ editando ? 'Editar trámite' : 'Registrar trámite' }}
          </h2>
          <p class="mt-1 text-xs text-gray-400">
            Completa la información de la solicitud.
          </p>
        </div>

        <button
          @click="limpiarFormulario"
          class="rounded-lg p-2 text-gray-400 hover:bg-gray-100"
          title="Limpiar formulario"
        >
          <X :size="19" />
        </button>
      </div>

      <form @submit.prevent="guardarTramite" class="grid grid-cols-1 gap-4 md:grid-cols-2">

        <div>
          <label class="mb-2 block text-xs font-semibold text-gray-600">
            Código del trámite
          </label>
          <input
            v-model="formulario.codigo"
            required
            minlength="3"
            maxlength="30"
            placeholder="TR-2026-001"
            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-blue-500"
          />
        </div>

        <div>
          <label class="mb-2 block text-xs font-semibold text-gray-600">
            Ciudadano
          </label>
          <select
            v-model="formulario.ciudadano_id"
            required
            class="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none focus:border-blue-500"
          >
            <option value="" disabled>Seleccionar ciudadano</option>
            <option
              v-for="ciudadano in ciudadanos"
              :key="ciudadano.id"
              :value="ciudadano.id"
            >
              {{ ciudadano.nombres }} {{ ciudadano.apellidos }}
            </option>
          </select>
        </div>

        <div>
          <label class="mb-2 block text-xs font-semibold text-gray-600">
            Asunto
          </label>
          <input
            v-model="formulario.asunto"
            required
            minlength="3"
            maxlength="200"
            placeholder="Solicitud de licencia"
            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-blue-500"
          />
        </div>

        <div>
          <label class="mb-2 block text-xs font-semibold text-gray-600">
            Tipo de trámite
          </label>
          <input
            v-model="formulario.tipo"
            required
            minlength="2"
            maxlength="100"
            placeholder="Licencia de funcionamiento"
            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-blue-500"
          />
        </div>

        <div>
          <label class="mb-2 block text-xs font-semibold text-gray-600">
            Estado
          </label>
          <select
            v-model="formulario.estado"
            class="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none focus:border-blue-500"
          >
            <option value="pendiente">Pendiente</option>
            <option value="en proceso">En proceso</option>
            <option value="completado">Completado</option>
          </select>
        </div>

        <div>
          <label class="mb-2 block text-xs font-semibold text-gray-600">
            Prioridad inicial
          </label>
          <select
            v-model="formulario.prioridad"
            class="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none focus:border-blue-500"
          >
            <option value="normal">Normal</option>
            <option value="alta">Alta</option>
            <option value="critica">Crítica</option>
          </select>
        </div>

        <div class="md:col-span-2">
          <label class="mb-2 block text-xs font-semibold text-gray-600">
            Descripción
          </label>
          <textarea
            v-model="formulario.descripcion"
            rows="3"
            placeholder="Descripción de la solicitud..."
            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-blue-500"
          ></textarea>
        </div>

        <div class="grid grid-cols-1 gap-3 rounded-xl bg-gray-50 p-4 sm:grid-cols-3 md:col-span-2">
          <label class="flex items-center gap-2 text-xs text-gray-600">
            <input
              v-model="formulario.urgente"
              type="checkbox"
              class="h-4 w-4 accent-blue-700"
            />
            Solicitud urgente
          </label>

          <label class="flex items-center gap-2 text-xs text-gray-600">
            <input
              v-model="formulario.documentos_completos"
              type="checkbox"
              class="h-4 w-4 accent-blue-700"
            />
            Documentos completos
          </label>

          <label class="flex items-center gap-2 text-xs text-gray-600">
            <input
              v-model="formulario.tipo_critico"
              type="checkbox"
              class="h-4 w-4 accent-blue-700"
            />
            Tipo crítico
          </label>
        </div>

        <div class="flex flex-wrap gap-3 md:col-span-2">
          <button
            type="submit"
            :disabled="guardando"
            class="rounded-xl bg-blue-700 px-5 py-3 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-50"
          >
            {{ guardando ? 'Guardando...' : editando ? 'Actualizar trámite' : 'Registrar trámite' }}
          </button>

          <button
            type="button"
            @click="limpiarFormulario"
            class="rounded-xl border border-gray-200 px-5 py-3 text-sm font-semibold text-gray-600 hover:bg-gray-50"
          >
            Limpiar
          </button>
        </div>
      </form>
    </section>

    <!-- Tabla -->
    <section class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">

      <div class="flex flex-col justify-between gap-4 border-b border-gray-100 p-5 sm:flex-row sm:items-center">
        <div>
          <h2 class="font-bold text-gray-900">Trámites registrados</h2>
          <p class="mt-1 text-xs text-gray-400">
            {{ totalTramites }} solicitudes en la base de datos.
          </p>
        </div>

        <div class="flex flex-wrap gap-2">
          <div class="flex items-center gap-2 rounded-lg border border-gray-200 px-3 py-2">
            <Search :size="15" class="text-gray-400" />
            <input
              v-model="busqueda"
              placeholder="Buscar trámite..."
              class="w-40 text-xs outline-none"
            />
          </div>

          <button
            @click="cargarDatos"
            class="rounded-lg bg-blue-50 p-2 text-blue-700 hover:bg-blue-100"
            title="Actualizar"
          >
            <RefreshCw :size="17" />
          </button>
        </div>
      </div>

      <div v-if="cargando" class="p-10 text-center text-sm text-gray-400">
        Cargando trámites...
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full min-w-[900px] text-left">
          <thead class="bg-gray-50 text-[11px] uppercase tracking-wider text-gray-400">
            <tr>
              <th class="px-5 py-4">Código</th>
              <th class="px-5 py-4">Asunto</th>
              <th class="px-5 py-4">Ciudadano</th>
              <th class="px-5 py-4">Fecha</th>
              <th class="px-5 py-4">Prioridad</th>
              <th class="px-5 py-4">Estado</th>
              <th class="px-5 py-4">Acciones</th>
            </tr>
          </thead>

          <tbody class="divide-y divide-gray-50">
            <tr
              v-for="tramite in tramitesFiltrados"
              :key="tramite.id"
              class="hover:bg-gray-50"
            >
              <td class="px-5 py-4 text-xs font-bold text-blue-700">
                {{ tramite.codigo }}
              </td>

              <td class="px-5 py-4 text-xs text-gray-700">
                {{ tramite.asunto }}
              </td>

              <td class="px-5 py-4 text-xs text-gray-600">
                {{ obtenerNombreCiudadano(tramite) }}
              </td>

              <td class="px-5 py-4 text-xs text-gray-500">
                {{ formatoFecha(tramite.fecha_registro) }}
              </td>

              <td class="px-5 py-4">
                <span
                  class="rounded-full px-2.5 py-1 text-[10px] font-semibold"
                  :class="clasePrioridad(tramite.prioridad)"
                >
                  {{ tramite.prioridad }}
                </span>
              </td>

              <td class="px-5 py-4 text-xs text-gray-600">
                {{ tramite.estado }}
              </td>

              <td class="px-5 py-4">
                <div class="flex items-center gap-2">
                  <button
                    @click="ejecutarMachineLearning(tramite.id)"
                    title="Clasificar prioridad con ML"
                    class="rounded-lg bg-purple-50 p-2 text-purple-700 hover:bg-purple-100"
                  >
                    <BrainCircuit :size="16" />
                  </button>

                  <button
                    @click="editarTramite(tramite)"
                    title="Editar"
                    class="rounded-lg bg-blue-50 p-2 text-blue-700 hover:bg-blue-100"
                  >
                    <Pencil :size="16" />
                  </button>

                  <button
                    @click="borrarTramite(tramite.id)"
                    title="Eliminar"
                    class="rounded-lg bg-red-50 p-2 text-red-700 hover:bg-red-100"
                  >
                    <Trash2 :size="16" />
                  </button>
                </div>
              </td>
            </tr>

            <tr v-if="tramitesFiltrados.length === 0">
              <td colspan="7" class="px-5 py-10 text-center text-sm text-gray-400">
                No se encontraron trámites.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

  </div>
</template>
