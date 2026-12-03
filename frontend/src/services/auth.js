
import api from './api'

export const iniciarSesion = async (correo, password) => {
  const respuesta = await api.post(
    '/auth/login',
    new URLSearchParams({
      username: correo,
      password,
    }),
    {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    }
  )

  return respuesta.data
}

export const obtenerPerfil = async () => {
  const respuesta = await api.get('/auth/me')
  return respuesta.data
}

export const cerrarSesion = () => {
  localStorage.removeItem('munia_token')
  localStorage.removeItem('munia_usuario')
}
