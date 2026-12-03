import api from './api'

export const actualizarPerfil = async (datos) => {
  const respuesta = await api.patch('/auth/me', datos)
  return respuesta.data
}

export const cambiarPassword = async (datos) => {
  const respuesta = await api.patch('/auth/me/password', datos)
  return respuesta.data
}