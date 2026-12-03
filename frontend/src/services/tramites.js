
import api from './api'

export const obtenerTramites = async () => {
  const respuesta = await api.get('/tramites/')
  return respuesta.data
}

export const registrarTramite = async (datos) => {
  const respuesta = await api.post('/tramites/', datos)
  return respuesta.data
}

export const actualizarTramite = async (id, datos) => {
  const respuesta = await api.put(`/tramites/${id}`, datos)
  return respuesta.data
}

export const eliminarTramite = async (id) => {
  await api.delete(`/tramites/${id}`)
}

export const clasificarTramite = async (id) => {
  const respuesta = await api.post(`/ml/tramite/${id}/prioridad`)
  return respuesta.data
}
