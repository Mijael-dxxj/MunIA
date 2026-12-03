
import api from './api'

export const obtenerCiudadanos = async () => {
  const respuesta = await api.get('/ciudadanos/')
  return respuesta.data
}

export const registrarCiudadano = async (datos) => {
  const respuesta = await api.post('/ciudadanos/', datos)
  return respuesta.data
}

export const actualizarCiudadano = async (id, datos) => {
  const respuesta = await api.put(`/ciudadanos/${id}`, datos)
  return respuesta.data
}

export const eliminarCiudadano = async (id) => {
  await api.delete(`/ciudadanos/${id}`)
}
