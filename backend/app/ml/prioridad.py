
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

# Datos sintéticos para el prototipo académico.
# Las etiquetas representan reglas de prioridad simuladas.
datos = []

for dias in range(0, 61, 5):
    for urgente in (0, 1):
        for documentos_completos in (0, 1):
            for tipo_critico in (0, 1):

                if urgente and dias >= 20:
                    prioridad = "critica"
                elif tipo_critico and dias >= 15:
                    prioridad = "critica"
                elif urgente or dias >= 15:
                    prioridad = "alta"
                elif not documentos_completos and dias >= 10:
                    prioridad = "alta"
                else:
                    prioridad = "normal"

                datos.append([
                    dias,
                    urgente,
                    documentos_completos,
                    tipo_critico,
                    prioridad
                ])

X = [fila[:4] for fila in datos]
y = [fila[4] for fila in datos]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

modelo = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)

modelo.fit(X_train, y_train)

precision = accuracy_score(y_test, modelo.predict(X_test))


def predecir_prioridad(
    dias_espera: int,
    urgente: bool,
    documentos_completos: bool,
    tipo_critico: bool
):
    entrada = [[
        dias_espera,
        int(urgente),
        int(documentos_completos),
        int(tipo_critico)
    ]]

    prioridad = modelo.predict(entrada)[0]

    probabilidades = modelo.predict_proba(entrada)[0]
    confianza = float(max(probabilidades))

    return {
        "prioridad": prioridad,
        "confianza": round(confianza, 4)
    }
