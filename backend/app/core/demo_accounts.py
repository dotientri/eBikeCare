DEMO_ACCOUNTS = (
    ("demo.admin@evcare.test", "EV Care Admin", "admin", None),
    ("demo.user@evcare.test", "EV Care Customer", "user", None),
    *(
        (
            f"demo.manager{index:02d}@evcare.test",
            f"EV Care Manager {index:02d}",
            "store_manager",
            index - 1,
        )
        for index in range(1, 11)
    ),
    *(
        (
            f"demo.staff{index:02d}@evcare.test",
            f"EV Care Staff {index:02d}",
            "staff",
            index - 1,
        )
        for index in range(1, 11)
    ),
)
