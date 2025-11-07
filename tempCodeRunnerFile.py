def edit_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a supplier to edit.")
                return
            supplier_id = tree.item(selected[0])['values'][0]
            supplier = db.execute(
                "SELECT * FROM Suppliers WHERE SupplierID = ? AND AdminID = (SELECT AdminID FROM Admin WHERE Email = ?)",
                (supplier_id, self.current_user.email), fetch=True
            )[0]

            self.clear_frame()
            tk.Label(self.current_frame, text="Edit Supplier", font=("Arial", 14)).pack(pady=10)
            fields = ["Supplier Name", "Contact Email", "Contact Phone", "Address"]
            entries = {}
            # Map entry keys to supplier dictionary keys
            field_to_supplier_key = {
                "supplier_name": "SupplierName",
                "contact_email": "ContactEmail",
                "contact_phone": "ContactPhone",
                "address": "Address"
            }
            for field in fields:
                frame = tk.Frame(self.current_frame)
                frame.pack(pady=5)
                tk.Label(frame, text=field + ":").pack(side="left")
                entry = tk.Entry(frame, width=50)
                key = field.lower().replace(" ", "_")
                entry.insert(0, supplier[field_to_supplier_key[key]])
                entry.pack(side="left")
                entries[key] = entry
