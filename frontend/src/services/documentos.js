
import api from './api'

// Obtener todos los documentos
export const obtenerDocumentos = async () => {
  const respuesta = await api.get('/documentos/')
  return respuesta.data
}

// Obtener documentos asociados a un trámite
export const obtenerDocumentosPorTramite = async (tramiteId) => {
  const respuesta = await api.get(`/documentos/tramite/${tramiteId}`)
  return respuesta.data
}

// Subir un documento PDF
export const subirDocumento = async (datos) => {
  const formulario = new FormData()

  formulario.append('nombre', datos.nombre)
  formulario.append('tramite_id', datos.tramite_id)
  formulario.append('archivo', datos.archivo)

  const respuesta = await api.post('/documentos/', formulario, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })

  return respuesta.data
}

// Eliminar un documento
export const eliminarDocumento = async (id) => {
  await api.delete(`/documentos/${id}`)
}
