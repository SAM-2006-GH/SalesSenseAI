from ui import *


class AdminUsers:
    def manage_users(self):
        self.page("Users", "Activate or deactivate accounts")
        c = self.card(self.row())
        t = self.table(c, ("ID", "Name", "Email", "Role", "Status"),
                       [(u.id, u.name, u.email, u.role, "Active" if u.is_active else "Inactive")
                        for u in repo.users(self.user)], 14)
        button(c, "Activate / Deactivate",
               lambda: (repo.toggle_user(self.user, self.selected(t)), self.manage_users())).pack(pady=10)
