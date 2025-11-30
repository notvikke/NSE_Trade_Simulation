# 🚀 GitHub Upload & Setup Instructions

This guide will help you upload this project to GitHub and set it up for others to use.

---

## 📤 Part 1: Uploading to GitHub

### Step 1: Create a New Repository on GitHub

1. Go to [GitHub](https://github.com) and log in
2. Click the **"+"** icon in the top-right corner → **"New repository"**
3. Fill in the details:
   - **Repository name**: `NSE_Trade_Simulation`
   - **Description**: "AI-powered NSE trading simulation bot using Google Gemini"
   - **Visibility**: ✅ **Public**
   - ⚠️ **DO NOT** check any of these boxes:
     - ❌ Add a README file
     - ❌ Add .gitignore
     - ❌ Choose a license
   
   (We already have these files in our project)

4. Click **"Create repository"**

### Step 2: Push Your Code to GitHub

After creating the repository, GitHub will show you some commands. **Ignore those** and use these instead:

Open PowerShell in your project directory (`d:\Trade bot`) and run:

```powershell
# Add your GitHub repository as the remote
# Replace YOUR_USERNAME with your actual GitHub username
git remote add origin https://github.com/YOUR_USERNAME/NSE_Trade_Simulation.git

# Rename the branch to 'main' (GitHub's default)
git branch -M main

# Push your code to GitHub
git push -u origin main
```

**Example** (if your username is `john_doe`):
```powershell
git remote add origin https://github.com/john_doe/NSE_Trade_Simulation.git
git branch -M main
git push -u origin main
```

### Step 3: Verify Upload

1. Refresh your GitHub repository page
2. You should see all your files uploaded
3. **Important**: Verify that `.env` file is **NOT visible** (it should be gitignored for security)
4. Verify that `.env.example` **IS visible** (this is the template for others)

---

## ✅ Security Checklist

Before making your repository public, verify:

- ✅ `.env` file is NOT in the repository (contains your API key)
- ✅ `.env.example` IS in the repository (template without actual key)
- ✅ `simulation_state.json` is NOT in the repository (runtime data)
- ✅ No API keys visible in any code files
- ✅ All API keys are loaded from environment variables

---

## 📥 Part 2: For Others to Clone & Setup

When someone wants to use your project, they should follow these steps:

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/NSE_Trade_Simulation.git
cd NSE_Trade_Simulation
```

### Step 2: Set Up Environment Variables

```bash
# Copy the example file to create your own .env
cp .env.example .env
```

Then edit the `.env` file and add your own Gemini API key:
```
GEMINI_API_KEY=your_actual_api_key_here
```

**Get a Gemini API Key**: https://makersuite.google.com/app/apikey

### Step 3: Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### Step 5: Run the Application

**Terminal 1 - Backend:**
```bash
python app.py
```
Backend runs on `http://127.0.0.1:5000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
Frontend runs on `http://localhost:5173`

### Step 6: Open in Browser

Navigate to `http://localhost:5173` to see the trading dashboard.

---

## 🔄 Making Updates After Initial Upload

If you make changes to your code and want to push updates to GitHub:

```bash
# Check what files have changed
git status

# Add all changed files
git add .

# Commit with a descriptive message
git commit -m "Description of your changes"

# Push to GitHub
git push
```

**Example workflow:**
```bash
git add .
git commit -m "Added new trading strategy feature"
git push
```

---

## 🌟 Optional: Enhance Your GitHub Repository

### Add Topics/Tags
On your GitHub repository page:
1. Click **"About"** (gear icon on the right)
2. Add topics: `trading`, `nse`, `ai`, `gemini`, `python`, `react`, `simulation`, `stock-market`, `algorithmic-trading`
3. Save changes

### Add a License
If you want others to use your code:
1. Click **"Add file"** → **"Create new file"**
2. Name it `LICENSE`
3. Click **"Choose a license template"**
4. Select **MIT License** (most permissive)
5. Commit the file

### Update README with Your Username
Edit `README.md` and replace `yourusername` with your actual GitHub username in the clone command.

---

## 🆘 Troubleshooting

### "fatal: remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/NSE_Trade_Simulation.git
```

### "Permission denied (publickey)"
Use HTTPS instead of SSH:
```bash
git remote set-url origin https://github.com/YOUR_USERNAME/NSE_Trade_Simulation.git
```

### "Updates were rejected"
```bash
git pull origin main --rebase
git push
```

### API Key Not Loading
Make sure:
1. `.env` file exists in the root directory
2. It contains: `GEMINI_API_KEY=your_key_here`
3. No spaces around the `=` sign
4. No quotes around the key

---

## 📞 Need Help?

- **GitHub Docs**: https://docs.github.com/en/get-started
- **Git Basics**: https://git-scm.com/book/en/v2/Getting-Started-Git-Basics
- **Gemini API**: https://ai.google.dev/docs

---

**Happy Trading! 🚀📈**
