
import api from './api'

// Consultar el estado y la precisión de validación del modelo
export const obtenerEstadoModelo = async () => {
  const respuesta = await api.get('/ml/estado')
  return respuesta.data
}

// Clasificar un trámite existente y guardar su prioridad en PostgreSQL
export const clasificarTramite = async (tramiteId) => {
  const respuesta = await api.post(`/ml/tramite/${tramiteId}/prioridad`)
  return respuesta.data
}
