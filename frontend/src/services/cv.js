
import api from './api'

export const analizarCurriculos = async ({ perfil, archivos }) => {
  const formulario = new FormData()

  formulario.append('perfil', perfil)

  for (const archivo of archivos) {
    formulario.append('archivos', archivo)
  }

  const respuesta = await api.post('/cv/analizar', formulario, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })

  return respuesta.data
}
