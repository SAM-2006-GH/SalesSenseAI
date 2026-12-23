
import ui
from tkinter import messagebox

class AdminDatasets:
    def admin_datasets(self):
        self.page("Datasets", "Metadata of every uploaded file")
        c = self.card(self.row())
        t = self.table(c, ("ID", "File", "Owner", "Rows", "Status", "Uploaded"),
                       [(d.id, d.filename, e, d.row_count, d.status, f"{d.uploaded_at:%d-%m-%Y}")
                        for d, e in repo.datasets(self.user)], 14)
        def delete():
            i = self.selected(t)
            if messagebox.askyesno("Delete", "Delete this dataset and its file?"):
                repo.delete_dataset(self.user, i); self.admin_datasets()
        button(c, "Delete selected", delete, "#c9303c").pack(pady=10)
