from src.controller import Controller
from src.database import RegistrationDatabase
from src.external_service import EmailNotificationService
from src.user_interface import ConsoleUserInterface
from src.validator import RegistrationValidator


def main() -> None:
    with RegistrationDatabase("registrations.db") as db:
        controller = Controller(
            validator=RegistrationValidator(),
            database=db,
            user_interface=ConsoleUserInterface(),
            external_service=EmailNotificationService(),
        )
        success, error = controller.run()
        print(f"Итог: success={success}, error={error!r}")


if __name__ == "__main__":
    main()
