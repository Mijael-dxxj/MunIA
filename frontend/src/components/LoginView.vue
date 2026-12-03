
<script setup>
import { ref } from 'vue'
import { BrainCircuit, Mail, Lock, Eye, EyeOff, LogIn } from 'lucide-vue-next'

const emit = defineEmits(['login'])

const correo = ref('')
const password = ref('')
const mostrarPassword = ref(false)
const cargando = ref(false)
const error = ref('')

const enviarLogin = () => {
  error.value = ''

  if (!correo.value.trim() || !password.value) {
    error.value = 'Completa tu correo y contraseña.'
    return
  }

  cargando.value = true

  emit('login', {
    correo: correo.value.trim().toLowerCase(),
    password: password.value
  })
}

const mostrarError = (mensaje) => {
  error.value = mensaje
  cargando.value = false
}

defineExpose({ mostrarError })
</script>

<template>
  <main class="flex min-h-screen items-center justify-center bg-[#f5f7fb] p-5">
    <section class="w-full max-w-md rounded-3xl bg-white p-8 shadow-xl shadow-blue-100/50">

      <div class="mb-8 text-center">
        <div class="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-700 text-white shadow-lg shadow-blue-200">
          <BrainCircuit :size="34" />
        </div>

        <h1 class="text-3xl font-bold text-gray-900">
          Mun<span class="text-blue-700">IA</span>
        </h1>

        <p class="mt-2 text-sm text-gray-500">
          Gestión Municipal Inteligente
        </p>
      </div>

      <div class="mb-7">
        <h2 class="text-xl font-bold text-gray-800">
          Bienvenido
        </h2>
        <p class="mt-1 text-sm text-gray-500">
          Ingresa tus credenciales para acceder al sistema.
        </p>
      </div>

      <form class="space-y-5" @submit.prevent="enviarLogin">

        <div>
          <label class="mb-2 block text-sm font-semibold text-gray-700">
            Correo electrónico
          </label>

          <div class="flex items-center gap-3 rounded-xl border border-gray-200 px-4 focus-within:border-blue-600">
            <Mail :size="19" class="text-gray-400" />
            <input
              v-model="correo"
              type="email"
              placeholder="admin@munia.com"
              autocomplete="username"
              class="w-full py-3 text-sm outline-none"
            />
          </div>
        </div>

        <div>
          <label class="mb-2 block text-sm font-semibold text-gray-700">
            Contraseña
          </label>

          <div class="flex items-center gap-3 rounded-xl border border-gray-200 px-4 focus-within:border-blue-600">
            <Lock :size="19" class="text-gray-400" />

            <input
              v-model="password"
              :type="mostrarPassword ? 'text' : 'password'"
              placeholder="Ingresa tu contraseña"
              autocomplete="current-password"
              class="w-full py-3 text-sm outline-none"
            />

            <button
              type="button"
              @click="mostrarPassword = !mostrarPassword"
              class="text-gray-400 hover:text-gray-700"
            >
              <Eye v-if="!mostrarPassword" :size="19" />
              <EyeOff v-else :size="19" />
            </button>
          </div>
        </div>

        <p v-if="error" class="rounded-xl bg-red-50 p-3 text-sm text-red-600">
          {{ error }}
        </p>

        <button
          type="submit"
          :disabled="cargando"
          class="flex w-full items-center justify-center gap-2 rounded-xl bg-blue-700 py-3.5 text-sm font-semibold text-white transition hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <LogIn :size="18" />
          {{ cargando ? 'Iniciando sesión...' : 'Iniciar sesión' }}
        </button>

      </form>

      <p class="mt-8 text-center text-xs text-gray-400">
        © 2026 MunIA · Sistema administrativo municipal
      </p>

    </section>
  </main>
</template>
