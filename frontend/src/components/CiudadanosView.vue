
<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  Users,
  Search,
  Plus,
  Pencil,
  Trash2,
  X,
  Save,
  RefreshCw,
  Mail,
  Phone,
  UserRound,
} from 'lucide-vue-next'

import {
  obtenerCiudadanos,
  registrarCiudadano,
  actualizarCiudadano,
  eliminarCiudadano,
} from '../services/ciudadanos'

const ciudadanos = ref([])
const cargando = ref(false)
const error = ref('')
const mensaje = ref('')
const busqueda = ref('')
const mostrarFormulario = ref(false)
const editandoId = ref(null)

const formulario = ref({
  nombres: '',
  apellidos: '',
  tipo_documento: 'DNI',
  numero_documento: '',
  correo: '',
  telefono: '',
})

const ciudadanosFiltrados = computed(() => {
  const termino = busqueda.value.trim().toLowerCase()

  if (!termino) return ciudadanos.value

  return ciudadanos.value.filter((ciudadano) => {
    const texto = [
      ciudadano.nombres,
      ciudadano.apellidos,
      ciudadano.numero_documento,
      ciudadano.correo,
      ciudadano.telefono,
    ].filter(Boolean).join(' ').toLowerCase()

    return texto.includes(termino)
  })
})

const nombreCompleto = (ciudadano) =>
  `${ciudadano.nombres} ${ciudadano.apellidos}`

function limpiarFormulario() {
  formulario.value = {
    nombres: '',
    apellidos: '',
    tipo_documento: 'DNI',
    numero_documento: '',
    correo: '',
    telefono: '',
  }

  editandoId.value = null
}

function abrirNuevo() {
  limpiarFormulario()
  error.value = ''
  mensaje.value = ''
  mostrarFormulario.value = true
}

function editarCiudadano(ciudadano) {
  formulario.value = {
    nombres: ciudadano.nombres ?? '',
    apellidos: ciudadano.apellidos ?? '',
    tipo_documento: ciudadano.tipo_documento ?? 'DNI',
    numero_documento: ciudadano.numero_documento ?? '',
    correo: ciudadano.correo ?? '',
    telefono: ciudadano.telefono ?? '',
  }

  editandoId.value = ciudadano.id
  error.value = ''
  mensaje.value = ''
  mostrarFormulario.value = true
}

function cerrarFormulario() {
  mostrarFormulario.value = false
  limpiarFormulario()
}

async function cargarCiudadanos() {
  cargando.value = true
  error.value = ''

  try {
    ciudadanos.value = await obtenerCiudadanos()
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      'No se pudo cargar la lista de ciudadanos. Verifica que el backend esté activo.'
  } finally {
    cargando.value = false
  }
}

async function guardarCiudadano() {
  error.value = ''
  mensaje.value = ''

  if (
    !formulario.value.nombres.trim() ||
    !formulario.value.apellidos.trim() ||
    !formulario.value.numero_documento.trim()
  ) {
    error.value = 'Completa nombres, apellidos y número de documento.'
    return
  }

  const datos = {
    nombres: formulario.value.nombres.trim(),
    apellidos: formulario.value.apellidos.trim(),
    tipo_documento: formulario.value.tipo_documento,
    numero_documento: formulario.value.numero_documento.trim(),
    correo: formulario.value.correo.trim() || null,
    telefono: formulario.value.telefono.trim() || null,
  }

  try {
    if (editandoId.value) {
      await actualizarCiudadano(editandoId.value, datos)
      mensaje.value = 'Ciudadano actualizado correctamente.'
    } else {
      await registrarCiudadano(datos)
      mensaje.value = 'Ciudadano registrado correctamente.'
    }

    cerrarFormulario()
    await cargarCiudadanos()
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      'No se pudo guardar el ciudadano. Verifica los datos e inténtalo nuevamente.'
  }
}

async function borrarCiudadano(ciudadano) {
  const confirmar = window.confirm(
    `¿Deseas eliminar el registro de ${nombreCompleto(ciudadano)}?`
  )

  if (!confirmar) return

  error.value = ''
  mensaje.value = ''

  try {
    await eliminarCiudadano(ciudadano.id)
    mensaje.value = 'Ciudadano eliminado correctamente.'
    await cargarCiudadanos()
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      'No se pudo eliminar. Es posible que el ciudadano tenga trámites asociados.'
  }
}

onMounted(cargarCiudadanos)
</script>

<template>
  <section class="space-y-6">
    <header class="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
      <div>
        <div class="mb-2 flex items-center gap-2 text-sm font-medium text-blue-600">
          <Users :size="17" />
          Gestión municipal
        </div>
        <h1 class="text-2xl font-bold text-slate-800">Ciudadanos</h1>
        <p class="mt-1 text-sm text-slate-500">
          Administra los datos de los ciudadanos registrados en el sistema.
        </p>
      </div>

      <button
        @click="abrirNuevo"
        class="flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700"
      >
        <Plus :size="18" />
        Registrar ciudadano
      </button>
    </header>

    <div class="grid gap-4 sm:grid-cols-2">
      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-500">Ciudadanos registrados</p>
            <p class="mt-2 text-3xl font-bold text-slate-800">
              {{ ciudadanos.length }}
            </p>
          </div>
          <div class="rounded-xl bg-blue-50 p-3 text-blue-600">
            <Users :size="24" />
          </div>
        </div>
      </div>

      <div class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-500">Resultados de búsqueda</p>
            <p class="mt-2 text-3xl font-bold text-slate-800">
              {{ ciudadanosFiltrados.length }}
            </p>
          </div>
          <div class="rounded-xl bg-violet-50 p-3 text-violet-600">
            <Search :size="24" />
          </div>
        </div>
      </div>
    </div>

    <div
      v-if="mensaje"
      class="rounded-xl border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700"
    >
      {{ mensaje }}
    </div>

    <div
      v-if="error"
      class="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
    >
      {{ error }}
    </div>

    <div
      v-if="mostrarFormulario"
      class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
    >
      <div class="mb-5 flex items-center justify-between">
        <div>
          <h2 class="font-bold text-slate-800">
            {{ editandoId ? 'Editar ciudadano' : 'Registrar ciudadano' }}
          </h2>
          <p class="mt-1 text-sm text-slate-500">
            Ingresa la información solicitada.
          </p>
        </div>

        <button
          @click="cerrarFormulario"
          class="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100"
          aria-label="Cerrar formulario"
        >
          <X :size="20" />
        </button>
      </div>

      <form @submit.prevent="guardarCiudadano" class="grid gap-4 md:grid-cols-2">
        <label class="space-y-1.5">
          <span class="text-sm font-medium text-slate-700">Nombres *</span>
          <input
            v-model="formulario.nombres"
            required
            maxlength="100"
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            placeholder="Ej. Juan Carlos"
          />
        </label>

        <label class="space-y-1.5">
          <span class="text-sm font-medium text-slate-700">Apellidos *</span>
          <input
            v-model="formulario.apellidos"
            required
            maxlength="100"
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            placeholder="Ej. Pérez Ramírez"
          />
        </label>

        <label class="space-y-1.5">
          <span class="text-sm font-medium text-slate-700">Tipo de documento</span>
          <select
            v-model="formulario.tipo_documento"
            class="w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 outline-none focus:border-blue-500"
          >
            <option value="DNI">DNI</option>
            <option value="CE">Carné de extranjería</option>
            <option value="Pasaporte">Pasaporte</option>
          </select>
        </label>

        <label class="space-y-1.5">
          <span class="text-sm font-medium text-slate-700">Número de documento *</span>
          <input
            v-model="formulario.numero_documento"
            required
            maxlength="20"
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 outline-none focus:border-blue-500"
            placeholder="Número de documento"
          />
        </label>

        <label class="space-y-1.5">
          <span class="text-sm font-medium text-slate-700">Correo electrónico</span>
          <input
            v-model="formulario.correo"
            type="email"
            maxlength="150"
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 outline-none focus:border-blue-500"
            placeholder="correo@ejemplo.com"
          />
        </label>

        <label class="space-y-1.5">
          <span class="text-sm font-medium text-slate-700">Teléfono</span>
          <input
            v-model="formulario.telefono"
            maxlength="20"
            class="w-full rounded-xl border border-slate-200 px-3 py-2.5 outline-none focus:border-blue-500"
            placeholder="Número de contacto"
          />
        </label>

        <div class="flex flex-wrap justify-end gap-3 pt-2 md:col-span-2">
          <button
            type="button"
            @click="cerrarFormulario"
            class="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-50"
          >
            Cancelar
          </button>
          <button
            type="submit"
            class="flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
          >
            <Save :size="17" />
            {{ editandoId ? 'Guardar cambios' : 'Registrar' }}
          </button>
        </div>
      </form>
    </div>

    <div class="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div class="flex flex-col justify-between gap-3 border-b border-slate-100 p-5 sm:flex-row sm:items-center">
        <div>
          <h2 class="font-bold text-slate-800">Directorio de ciudadanos</h2>
          <p class="mt-1 text-sm text-slate-500">
            Registros almacenados en la base de datos.
          </p>
        </div>

        <div class="flex gap-2">
          <div class="relative min-w-0 flex-1 sm:w-72">
            <Search
              :size="17"
              class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              v-model="busqueda"
              class="w-full rounded-xl border border-slate-200 py-2.5 pl-9 pr-3 text-sm outline-none focus:border-blue-500"
              placeholder="Buscar ciudadano..."
            />
          </div>

          <button
            @click="cargarCiudadanos"
            class="rounded-xl border border-slate-200 px-3 text-slate-600 hover:bg-slate-50"
            title="Actualizar lista"
          >
            <RefreshCw :size="17" />
          </button>
        </div>
      </div>

      <div v-if="cargando" class="p-10 text-center text-sm text-slate-500">
        Cargando ciudadanos...
      </div>

      <div v-else-if="ciudadanosFiltrados.length === 0" class="p-12 text-center">
        <UserRound :size="38" class="mx-auto mb-3 text-slate-300" />
        <p class="font-medium text-slate-700">No se encontraron ciudadanos</p>
        <p class="mt-1 text-sm text-slate-500">
          Registra un ciudadano o modifica tu búsqueda.
        </p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full min-w-[760px] text-left text-sm">
          <thead class="bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th class="px-5 py-4 font-semibold">Ciudadano</th>
              <th class="px-5 py-4 font-semibold">Documento</th>
              <th class="px-5 py-4 font-semibold">Contacto</th>
              <th class="px-5 py-4 text-right font-semibold">Acciones</th>
            </tr>
          </thead>

          <tbody class="divide-y divide-slate-100">
            <tr
              v-for="ciudadano in ciudadanosFiltrados"
              :key="ciudadano.id"
              class="transition hover:bg-slate-50"
            >
              <td class="px-5 py-4">
                <div class="font-semibold text-slate-800">
                  {{ nombreCompleto(ciudadano) }}
                </div>
                <div class="mt-1 text-xs text-slate-400">
                  ID: {{ ciudadano.id }}
                </div>
              </td>

              <td class="px-5 py-4">
                <div class="font-medium text-slate-700">
                  {{ ciudadano.tipo_documento }}:
                  {{ ciudadano.numero_documento }}
                </div>
              </td>

              <td class="px-5 py-4">
                <div class="flex items-center gap-2 text-slate-600">
                  <Mail :size="14" />
                  {{ ciudadano.correo || 'Sin correo' }}
                </div>
                <div class="mt-1 flex items-center gap-2 text-xs text-slate-500">
                  <Phone :size="13" />
                  {{ ciudadano.telefono || 'Sin teléfono' }}
                </div>
              </td>

              <td class="px-5 py-4">
                <div class="flex justify-end gap-2">
                  <button
                    @click="editarCiudadano(ciudadano)"
                    class="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                    title="Editar ciudadano"
                  >
                    <Pencil :size="17" />
                  </button>
                  <button
                    @click="borrarCiudadano(ciudadano)"
                    class="rounded-lg p-2 text-red-500 hover:bg-red-50"
                    title="Eliminar ciudadano"
                  >
                    <Trash2 :size="17" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>
