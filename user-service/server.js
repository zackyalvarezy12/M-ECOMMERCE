const express = require("express")
const cors = require("cors")
const app = express()
const PORT = process.env.PORT || 4000

// === PERBAIKAN 1: Impor instance Sequelize dari database.js ===
const sequelize = require("./database") 
// =============================================================

const User = require("./models/User")

app.use(cors())
app.use(express.json())

// --- API ROUTES (TIDAK BERUBAH) ---

app.get("/users", async (req, res) => {
  try {
    const users = await User.findAll()
    res.json(users)
  } catch (err) {
    // Penanganan error yang lebih aman disarankan di sini
    res.status(500).json({ error: err.message }) 
  }
})

app.get("/users/:id", async (req, res) => {
  const { id } = req.params
  try {
    const user = await User.findByPk(id)
    if (!user) return res.status(404).json({ error: "User tidak ditemukan" })
    res.json(user)
  } catch (err) {
    res.status(500).json({ error: err.message })
  }
})

app.post("/users", async (req, res) => {
  const { name, email, role } = req.body
  const errors = {}

  if (!name) errors.name = "Name wajib diisi"
  if (!email) errors.email = "Email wajib diisi"
  if (!role) errors.role = "Role wajib diisi"

  if (Object.keys(errors).length > 0) {
    return res.status(400).json({ errors })
  }

  try {
    const newUser = await User.create({ name, email, role })
    res.status(201).json(newUser)
  } catch (err) {
    res.status(500).json({ error: err.message })
  }
})

app.get("/", (req, res) => {
  res.send("API User Service Running")
})

// === PERBAIKAN 2: Sinkronkan Model, lalu Jalankan Server ===
sequelize.sync({ alter: true }) // Gunakan { alter: true } untuk membuat tabel yang hilang
  .then(() => {
    // Setelah sinkronisasi database berhasil, baru jalankan server Express
    app.listen(PORT, () => console.log(`Server running on port ${PORT}`))
    console.log('Database synced. Server is listening on port', PORT);
  })
  .catch(err => {
    console.error('Failed to sync database:', err);
    process.exit(1); // Keluar jika koneksi database gagal total
  });
// =========================================================