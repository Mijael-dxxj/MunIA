
import api from './api'

export const obtenerNotificaciones = async (ciudadanoId) => {
  const { data } = await api.get(
    `/notificaciones/ciudadano/${ciudadanoId}`
  )
  return data
}

export const contarNotificacionesNoLeidas = async (ciudadanoId) => {
  const { data } = await api.get(
    `/notificaciones/ciudadano/${ciudadanoId}/no-leidas/count`
  )
  return data.no_leidas
}

export const marcarNotificacionLeida = async (id) => {
  const { data } = await api.put(
    `/notificaciones/${id}/leer`
  )
  return data
}

export const marcarTodasLeidas = async (ciudadanoId) => {
  const { data } = await api.put(
    `/notificaciones/ciudadano/${ciudadanoId}/leer-todas`
  )
  return data
}
