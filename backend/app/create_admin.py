
from getpass import getpass

from app.database import SessionLocal
from app.models.usuario import Usuario
from app.security import hash_password


def crear_administrador():
    db = SessionLocal()

    try:
        # Evitar crear otro administrador inicial
        administrador = db.query(Usuario).filter(
            Usuario.rol == "admin"
        ).first()

        if administrador:
            print("Ya existe un administrador registrado.")
            return

        print("\n=== CREAR ADMINISTRADOR DE MunIA ===\n")

        nombre = input("Nombre completo: ").strip()
        correo = input("Correo electrónico: ").strip().lower()

        if not nombre or not correo:
            print("El nombre y el correo son obligatorios.")
            return

        existente = db.query(Usuario).filter(
            Usuario.correo == correo
        ).first()

        if existente:
            print("Ya existe un usuario con ese correo.")
            return

        password = getpass("Contraseña: ")
        confirmacion = getpass("Confirmar contraseña: ")

        if len(password) < 8:
            print("La contraseña debe tener al menos 8 caracteres.")
            return

        if password != confirmacion:
            print("Las contraseñas no coinciden.")
            return

        usuario = Usuario(
            nombre=nombre,
            correo=correo,
            password_hash=hash_password(password),
            rol="admin",
            activo=True
        )

        db.add(usuario)
        db.commit()

        print("\nAdministrador creado correctamente.")
        print(f"Correo: {correo}")

    except Exception as error:
        db.rollback()
        print(f"Error al crear administrador: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    crear_administrador()
