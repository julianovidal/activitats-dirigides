import os
import sys
import datetime
import yaml
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

loaded = load_dotenv(verbose=True)
print(f"1. Python Executable: {sys.executable}")
print(f"2. Dotenv Loaded: {loaded}")
print(f"3. Current Working Directory: {os.getcwd()}")

URL_INICIO = "https://eurofitness-estaciodelnord.miclubonline.net"
USER = os.environ.get("USER_ID")
PASSWORD = os.environ.get("USER_PASSWORD")


def check_for_activities():
    with open("activity_config.yaml", "r") as f:
        activities_list = yaml.safe_load(f)
        if activities_list:
            for activity_config in activities_list["activities"]:
                activity_time_start_str = activity_config["time-start"]
                activity_time_end_str = activity_config["time-end"]
                # Assuming activity_config also contains a 'date' key, e.g., "YYYY-MM-DD"
                # Or, if 'time' itself is a full datetime string, adjust the parsing accordingly.
                # For this example, let's assume 'activity_config["date"]' exists and 'activity_time_str' is "HH:MM".
                activity_date_str = activity_config["date"]  # Assuming this key exists
                activity_datetime_full_str = (
                    f"{activity_date_str} {activity_time_start_str}"
                )

                # Adjust the format string based on your actual data in activity_config.yaml
                activity_datetime = datetime.datetime.strptime(
                    activity_datetime_full_str, "%Y-%m-%d %H:%M"
                )

                current_datetime = datetime.datetime.now()
                twenty_four_hours_in_the_future = current_datetime + datetime.timedelta(hours=24)

                if activity_datetime > twenty_four_hours_in_the_future:
                    print(
                        f"Activity '{activity_config['name']}' at {activity_datetime} is more than 24 hours. Skipping."
                    )
                else:
                    print(
                        f"Activity '{activity_config['name']}' at {activity_datetime} is less than 24 hours."
                    )
                    return True
    return False


def jls_extract_def(activity_config, page):
    activity_time_start_str = activity_config["time-start"]
    activity_time_end_str = activity_config["time-end"]
    # Assuming activity_config also contains a 'date' key, e.g., "YYYY-MM-DD"
    # Or, if 'time' itself is a full datetime string, adjust the parsing accordingly.
    # For this example, let's assume 'activity_config["date"]' exists and 'activity_time_str' is "HH:MM".
    activity_date_str = activity_config["date"]  # Assuming this key exists
    activity_datetime_full_str = f"{activity_date_str} {activity_time_start_str}"

    # Adjust the format string based on your actual data in activity_config.yaml
    activity_datetime = datetime.datetime.strptime(
        activity_datetime_full_str, "%Y-%m-%d %H:%M"
    )

    current_datetime = datetime.datetime.now()
    twenty_four_hours_in_the_future = current_datetime + datetime.timedelta(hours=24)

    if activity_datetime > twenty_four_hours_in_the_future:
        print(
            f"Activity '{activity_config['name']}' at {activity_datetime} is more than 24 hours. Skipping."
        )
        return

    activity_time = f"{activity_time_start_str} - {activity_time_end_str}"  # Keep the original string for locator
    activity_name = activity_config["name"]
    activity_room = activity_config["room"]

    actividad = (
        page.locator("a.fc-event", has_text=activity_time)
        .filter(has_text=activity_name)
        .filter(has_text=activity_room)
    )

    # Esperar a que la clase esté visible
    actividad.wait_for()

    print(">>> Actividad encontrada, haciendo clic...")
    actividad.click()

    # # 5) Esperar popup y hacer clic en "Reserva"
    popup_reserva = page.locator("a.btn.btn-success", has_text="Reserva")
    popup_reserva.wait_for()

    # print(">>> Popup cargado, clic en RESERVA...")
    popup_reserva.click()

    # # 6) Esperar la página de confirmación
    page.wait_for_load_state("networkidle")

    print(">>> Clase reservada")

    # Mantener el navegador abierto 10 segundos
    page.wait_for_timeout(10000)


def main():
    if not check_for_activities():
        print(">>> No hay actividades para reservar")
        return

    with sync_playwright() as p:
        import os

        headless_env = os.getenv("HEADLESS", "true").lower() == "true"
        browser = p.chromium.launch(headless=headless_env)
        page = browser.new_page()

        # 1) Abrir la web
        page.goto(URL_INICIO)

        # 2) Hacer login
        # Ajusta los selectores según la página real
        page.fill("#edit-name", USER)
        page.fill("#edit-pass", PASSWORD)
        page.click("#edit-submit")

        page.wait_for_load_state("networkidle")

        print(">>> Sesión iniciada correctamente")

        # 3) Localizar la actividad por texto combinado
        # Cargar detalles de la actividad desde un archivo YAML
        with open("activity_config.yaml", "r") as f:
            activities_list = yaml.safe_load(f)

        if activities_list:
            print(">>> Actividades cargadas correctamente")

            for activity_config in activities_list["activities"]:

                print(
                    f">>> Reservando actividad {activity_config['name']} a las {activity_config['time-start']} en la sala {activity_config['room']}"
                )

                # 4) Acceder al enlace de la clase
                # Pásame el link concreto de la clase o la ruta dentro del site
                enlace_clase = (
                    "https://eurofitness-estaciodelnord.miclubonline.net/dirigidas"
                )
                page.goto(enlace_clase)

                page.wait_for_load_state("networkidle")

                print(">>> Pagina de actividades cargada correctamente")

                try:
                    jls_extract_def(activity_config, page)
                except Exception as e:
                    print(f">>> Error al reservar actividad: {e}")
        else:
            print("No se encontraron actividades")

        browser.close()


if __name__ == "__main__":
    main()
