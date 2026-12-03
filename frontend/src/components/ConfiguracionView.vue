
<script setup>
import { ref, watch } from 'vue'
import { actualizarPerfil, cambiarPassword } from '../services/configuracion'
import {
  UserRound,
  ShieldCheck,
  Save,
  LockKeyhole,
  Eye,
  EyeOff,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
} from 'lucide-vue-next'

const props = defineProps({
  usuario: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['perfil-actualizado'])

const nombre = ref('')
const correo = ref('')
const passwordActual = ref('')
const passwordNueva = ref('')
const confirmarPassword = ref('')

const mostrarPasswordActual = ref(false)
const mostrarPasswordNueva = ref(false)

const guardandoPerfil = ref(false)
const guardandoPassword = ref(false)

const mensajePerfil = ref('')
const errorPerfil = ref('')
const mensajePassword = ref('')
const errorPassword = ref('')

watch(
  () => props.usuario,
  (usuario) => {
    nombre.value = usuario?.nombre || ''
    correo.value = usuario?.correo || ''
  },
  { immediate: true }
)

const guardarPerfil = async () => {
  mensajePerfil.value = ''
  errorPerfil.value = ''

  if (!nombre.value.trim() || !correo.value.trim()) {
    errorPerfil.value = 'Completa todos los campos.'
    return
  }

  guardandoPerfil.value = true

  try {
    const respuesta = await actualizarPerfil({
      nombre: nombre.value.trim(),
      correo: correo.value.trim(),
    })

    emit('perfil-actualizado', respuesta.user)
    mensajePerfil.value = respuesta.mensaje
  } catch (error) {
    errorPerfil.value =
      error.response?.data?.detail ||
      'No se pudo actualizar el perfil.'
  } finally {
    guardandoPerfil.value = false
  }
}

const guardarPassword = async () => {
  mensajePassword.value = ''
  errorPassword.value = ''

  if (!passwordActual.value || !passwordNueva.value || !confirmarPassword.value) {
    errorPassword.value = 'Completa todos los campos.'
    return
  }

  if (passwordNueva.value.length < 8) {
    errorPassword.value = 'La nueva contraseña debe tener al menos 8 caracteres.'
    return
  }

  if (passwordNueva.value !== confirmarPassword.value) {
    errorPassword.value = 'Las contraseñas nuevas no coinciden.'
    return
  }

  guardandoPassword.value = true

  try {
    const respuesta = await cambiarPassword({
      password_actual: passwordActual.value,
      password_nueva: passwordNueva.value,
    })

    mensajePassword.value = respuesta.mensaje

    passwordActual.value = ''
    passwordNueva.value = ''
    confirmarPassword.value = ''
  } catch (error) {
    errorPassword.value =
      error.response?.data?.detail ||
      'No se pudo cambiar la contraseña.'
  } finally {
    guardandoPassword.value = false
  }
}
</script>

<template>
  <div class="space-y-6">

    <div>
      <h2 class="text-2xl font-bold text-gray-900">
        Configuración
      </h2>
      <p class="mt-1 text-sm text-gray-500">
        Administra tu información personal y la seguridad de tu cuenta.
      </p>
    </div>

    <!-- Perfil -->
    <section class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
      <div class="mb-6 flex items-center gap-3">
        <div class="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-700">
          <UserRound :size="22" />
        </div>

        <div>
          <h3 class="font-bold text-gray-900">Información personal</h3>
          <p class="text-xs text-gray-500">
            Actualiza los datos de tu cuenta.
          </p>
        </div>
      </div>

      <form @submit.prevent="guardarPerfil" class="space-y-5">
        <div>
          <label class="mb-2 block text-sm font-medium text-gray-700">
            Nombre completo
          </label>
          <input
            v-model="nombre"
            type="text"
            maxlength="100"
            required
            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            placeholder="Tu nombre"
          />
        </div>

        <div>
          <label class="mb-2 block text-sm font-medium text-gray-700">
            Correo electrónico
          </label>
          <input
            v-model="correo"
            type="email"
            maxlength="150"
            required
            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            placeholder="correo@munia.com"
          />
        </div>

        <div class="grid gap-4 sm:grid-cols-2">
          <div>
            <label class="mb-2 block text-sm font-medium text-gray-700">
              Rol de usuario
            </label>
            <input
              :value="usuario.rol"
              disabled
              class="w-full rounded-xl border border-gray-200 bg-gray-50 px-4 py-3 text-sm capitalize text-gray-500"
            />
          </div>

          <div>
            <label class="mb-2 block text-sm font-medium text-gray-700">
              Estado de la cuenta
            </label>
            <div class="flex h-[46px] items-center gap-2 rounded-xl border border-gray-200 bg-gray-50 px-4 text-sm">
              <span
                class="h-2.5 w-2.5 rounded-full"
                :class="usuario.activo ? 'bg-green-500' : 'bg-red-500'"
              ></span>
              <span :class="usuario.activo ? 'text-green-700' : 'text-red-700'">
                {{ usuario.activo ? 'Activa' : 'Inactiva' }}
              </span>
            </div>
          </div>
        </div>

        <div v-if="mensajePerfil" class="flex items-center gap-2 rounded-xl bg-green-50 p-3 text-sm text-green-700">
          <CheckCircle2 :size="18" />
          {{ mensajePerfil }}
        </div>

        <div v-if="errorPerfil" class="flex items-center gap-2 rounded-xl bg-red-50 p-3 text-sm text-red-700">
          <AlertCircle :size="18" />
          {{ errorPerfil }}
        </div>

        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="guardandoPerfil"
            class="flex items-center gap-2 rounded-xl bg-blue-700 px-5 py-3 text-sm font-semibold text-white transition hover:bg-blue-800 disabled:opacity-60"
          >
            <LoaderCircle v-if="guardandoPerfil" :size="17" class="animate-spin" />
            <Save v-else :size="17" />
            {{ guardandoPerfil ? 'Guardando...' : 'Guardar cambios' }}
          </button>
        </div>
      </form>
    </section>

    <!-- Seguridad -->
    <section class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
      <div class="mb-6 flex items-center gap-3">
        <div class="flex h-11 w-11 items-center justify-center rounded-xl bg-green-50 text-green-700">
          <ShieldCheck :size="22" />
        </div>

        <div>
          <h3 class="font-bold text-gray-900">Seguridad de la cuenta</h3>
          <p class="text-xs text-gray-500">
            Cambia tu contraseña de acceso.
          </p>
        </div>
      </div>

      <form @submit.prevent="guardarPassword" class="space-y-5">
        <div>
          <label class="mb-2 block text-sm font-medium text-gray-700">
            Contraseña actual
          </label>
          <div class="relative">
            <input
              v-model="passwordActual"
              :type="mostrarPasswordActual ? 'text' : 'password'"
              autocomplete="current-password"
              class="w-full rounded-xl border border-gray-200 px-4 py-3 pr-12 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              placeholder="Ingresa tu contraseña actual"
            />
            <button
              type="button"
              @click="mostrarPasswordActual = !mostrarPasswordActual"
              class="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400"
            >
              <Eye v-if="!mostrarPasswordActual" :size="18" />
              <EyeOff v-else :size="18" />
            </button>
          </div>
        </div>

        <div>
          <label class="mb-2 block text-sm font-medium text-gray-700">
            Nueva contraseña
          </label>
          <div class="relative">
            <input
              v-model="passwordNueva"
              :type="mostrarPasswordNueva ? 'text' : 'password'"
              autocomplete="new-password"
              minlength="8"
              maxlength="128"
              class="w-full rounded-xl border border-gray-200 px-4 py-3 pr-12 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              placeholder="Mínimo 8 caracteres"
            />
            <button
              type="button"
              @click="mostrarPasswordNueva = !mostrarPasswordNueva"
              class="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400"
            >
              <Eye v-if="!mostrarPasswordNueva" :size="18" />
              <EyeOff v-else :size="18" />
            </button>
          </div>
        </div>

        <div>
          <label class="mb-2 block text-sm font-medium text-gray-700">
            Confirmar nueva contraseña
          </label>
          <input
            v-model="confirmarPassword"
            type="password"
            autocomplete="new-password"
            maxlength="128"
            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            placeholder="Repite la nueva contraseña"
          />
        </div>

        <div v-if="mensajePassword" class="flex items-center gap-2 rounded-xl bg-green-50 p-3 text-sm text-green-700">
          <CheckCircle2 :size="18" />
          {{ mensajePassword }}
        </div>

        <div v-if="errorPassword" class="flex items-center gap-2 rounded-xl bg-red-50 p-3 text-sm text-red-700">
          <AlertCircle :size="18" />
          {{ errorPassword }}
        </div>

        <div class="flex justify-end">
          <button
            type="submit"
            :disabled="guardandoPassword"
            class="flex items-center gap-2 rounded-xl bg-gray-900 px-5 py-3 text-sm font-semibold text-white transition hover:bg-gray-800 disabled:opacity-60"
          >
            <LoaderCircle v-if="guardandoPassword" :size="17" class="animate-spin" />
            <LockKeyhole v-else :size="17" />
            {{ guardandoPassword ? 'Actualizando...' : 'Cambiar contraseña' }}
          </button>
        </div>
      </form>
    </section>

  </div>
</template>
