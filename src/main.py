"""Ejecución de ejemplo con operaciones correctas y errores controlados."""

import logging
from pathlib import Path

from excepciones import ErrorSistema
from modelos import AlquilerEquipo, Asesoria, Cliente, ReservaSala
from sistema import SistemaGestion


def preparar_log():
    """Crea la carpeta de salida y configura el archivo de eventos."""
    carpeta = Path(__file__).resolve().parent.parent / "logs"
    carpeta.mkdir(exist_ok=True)
    archivo = carpeta / "sistema.log"
    logging.basicConfig(
        filename=archivo,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
        force=True,
    )


def ejecutar_operacion(titulo, operacion):
    """Ejecuta una operación sin detener la demostración si falla."""
    print(f"\n{titulo}")
    try:
        resultado = operacion()
    except (ErrorSistema, TypeError, ValueError) as error:
        logging.exception("Error en la operación: %s", titulo)
        print(f"Error controlado: {error}")
    except Exception as error:
        logging.exception("Error inesperado en la operación: %s", titulo)
        print(f"Error inesperado controlado: {error}")
    else:
        print(f"Resultado: {resultado}")
    finally:
        print("Operación finalizada.")


def simular_operaciones():
    """Muestra más de diez operaciones de clientes, servicios y reservas."""
    sistema = SistemaGestion()
    cliente_ana = Cliente("C01", "Ana Pérez", "ana@correo.com")
    cliente_luis = Cliente("C02", "Luis Mora", "luis@correo.com")
    sala = ReservaSala("S01", "Sala Norte", 45000, 12)
    equipo = AlquilerEquipo("S02", "Portátil", 30000, 5)
    asesoria = Asesoria("S03", "Python inicial", 60000, "Camila Rojas")

    ejecutar_operacion("1. Registrar cliente válido", lambda: sistema.registrar_cliente(cliente_ana).descripcion())
    ejecutar_operacion("2. Registrar segundo cliente", lambda: sistema.registrar_cliente(cliente_luis).descripcion())
    ejecutar_operacion("3. Intentar registrar correo repetido", lambda: sistema.registrar_cliente(Cliente("C03", "Ana Pérez", "ANA@correo.com")))
    ejecutar_operacion("4. Registrar sala", lambda: sistema.registrar_servicio(sala).descripcion())
    ejecutar_operacion("5. Registrar equipo", lambda: sistema.registrar_servicio(equipo).descripcion())
    ejecutar_operacion("6. Registrar asesoría", lambda: sistema.registrar_servicio(asesoria).descripcion())
    ejecutar_operacion("7. Intentar crear servicio con tarifa inválida", lambda: ReservaSala("S04", "Sala Sur", -1000, 6))
    ejecutar_operacion("8. Crear reserva de sala", lambda: sistema.crear_reserva("R01", cliente_ana, sala, 2).descripcion())
    ejecutar_operacion("9. Crear reserva de equipo", lambda: sistema.crear_reserva("R02", cliente_luis, equipo, 3).descripcion())
    ejecutar_operacion("10. Intentar reservar más de 12 horas", lambda: sistema.crear_reserva("R03", cliente_ana, sala, 13))
    reserva_sala = sistema.reservas[0]
    ejecutar_operacion("11. Confirmar reserva", lambda: (reserva_sala.confirmar(), reserva_sala.descripcion())[1])
    ejecutar_operacion("12. Calcular costo sin ajustes", lambda: f"${sala.calcular_costo(2):,.2f}")
    ejecutar_operacion("13. Calcular costo con descuento e impuesto", lambda: f"${sala.calcular_costo(2, 10, 19):,.2f}")
    ejecutar_operacion("14. Procesar reserva confirmada", lambda: f"${reserva_sala.procesar(10, 19):,.2f}")

    def procesar_con_descuento_invalido():
        """Provoca un error de cálculo para mostrar el encadenamiento."""
        reserva = sistema.crear_reserva("R05", cliente_ana, sala, 1)
        reserva.confirmar()
        return reserva.procesar(150, 0)

    ejecutar_operacion("15. Procesar reserva con descuento inválido", procesar_con_descuento_invalido)
    ejecutar_operacion("16. Crear reserva de asesoría", lambda: sistema.crear_reserva("R04", cliente_ana, asesoria, 1).descripcion())
    reserva_equipo = sistema.reservas[1]
    ejecutar_operacion("17. Cancelar reserva de equipo", lambda: (reserva_equipo.cancelar(), reserva_equipo.descripcion())[1])


if __name__ == "__main__":
    preparar_log()
    print("Sistema de Gestión de Software FJ")
    simular_operaciones()
    print("\nLa demostración terminó. Revisa la carpeta logs para ver los eventos.")
