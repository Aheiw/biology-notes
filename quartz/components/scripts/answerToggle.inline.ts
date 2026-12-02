const LEFT_KEY = "quartz-left-collapsed"

function applyLeftState(collapsed: boolean) {
  if (collapsed) {
    document.documentElement.setAttribute("data-left-collapsed", "true")
  } else {
    document.documentElement.removeAttribute("data-left-collapsed")
  }
}

function setupStudyToolbar() {
  const article = document.querySelector("article")
  if (!article) return

  document.querySelectorAll(".chem-study-toolbar").forEach((el) => el.remove())

  const savedCollapsed = localStorage.getItem(LEFT_KEY) === "true"
  applyLeftState(savedCollapsed)

  const callouts = Array.from(article.querySelectorAll<HTMLElement>(".callout.is-collapsible"))

  const toolbar = document.createElement("div")
  toolbar.className = "chem-study-toolbar"

  const btnSidebar = document.createElement("button")
  btnSidebar.type = "button"
  btnSidebar.className = "chem-study-btn chem-sidebar-toggle"

  const syncSidebarLabel = () => {
    const collapsed = document.documentElement.getAttribute("data-left-collapsed") === "true"
    btnSidebar.textContent = collapsed ? "展开目录栏" : "收起目录栏"
    btnSidebar.setAttribute("aria-pressed", collapsed ? "true" : "false")
  }
  syncSidebarLabel()

  btnSidebar.addEventListener("click", () => {
    const collapsed = document.documentElement.getAttribute("data-left-collapsed") === "true"
    const next = !collapsed
    applyLeftState(next)
    localStorage.setItem(LEFT_KEY, next ? "true" : "false")
    syncSidebarLabel()
  })

  toolbar.appendChild(btnSidebar)

  if (callouts.length > 0) {
    const btnAns = document.createElement("button")
    btnAns.type = "button"
    btnAns.className = "chem-study-btn"

    const syncLabel = () => {
      const allOpen = callouts.every((c) => !c.classList.contains("is-collapsed"))
      btnAns.textContent = allOpen ? "隐藏全部答案" : "显示全部答案"
      btnAns.setAttribute("aria-pressed", allOpen ? "true" : "false")
    }
    syncLabel()

    btnAns.addEventListener("click", () => {
      const allOpen = callouts.every((c) => !c.classList.contains("is-collapsed"))
      for (const c of callouts) {
        const isCollapsed = c.classList.contains("is-collapsed")
        if (allOpen && !isCollapsed) {
          c.querySelector<HTMLElement>(".callout-title")?.click()
        } else if (!allOpen && isCollapsed) {
          c.querySelector<HTMLElement>(".callout-title")?.click()
        }
      }
      setTimeout(syncLabel, 0)
    })

    for (const c of callouts) {
      c.querySelector(".callout-title")?.addEventListener("click", () => {
        setTimeout(syncLabel, 0)
      })
    }

    toolbar.appendChild(btnAns)
  }

  article.prepend(toolbar)
}

document.addEventListener("nav", setupStudyToolbar)
if (document.readyState !== "loading") {
  setupStudyToolbar()
} else {
  document.addEventListener("DOMContentLoaded", setupStudyToolbar)
}
