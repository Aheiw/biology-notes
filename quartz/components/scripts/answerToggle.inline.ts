const LEFT_KEY = "quartz-left-collapsed"

function applyLeftState(collapsed: boolean) {
  if (collapsed) {
    document.documentElement.setAttribute("data-left-collapsed", "true")
  } else {
    document.documentElement.removeAttribute("data-left-collapsed")
  }
}

function positionEdgeHandle(btn: HTMLButtonElement) {
  const sidebarLeft = document.querySelector<HTMLElement>(".sidebar.left")
  const collapsed = document.documentElement.getAttribute("data-left-collapsed") === "true"
  if (!sidebarLeft) {
    btn.style.display = "none"
    return
  }
  const style = getComputedStyle(sidebarLeft)
  // Mobile layout turns .sidebar.left into a top row
  if (!collapsed && style.flexDirection !== "column") {
    btn.style.display = "none"
    return
  }
  if (window.innerWidth < 800 && !collapsed) {
    btn.style.display = "none"
    return
  }

  btn.style.display = "flex"
  if (collapsed) {
    btn.style.left = "8px"
    btn.style.transform = "translateY(-50%)"
    btn.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"></polyline></svg>`
    btn.title = "展开目录栏"
    btn.setAttribute("aria-label", "展开目录栏")
  } else {
    const rect = sidebarLeft.getBoundingClientRect()
    const boundaryX = Math.max(24, Math.round(rect.right))
    btn.style.left = `${boundaryX}px`
    btn.style.transform = "translate(-50%, -50%)"
    btn.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 18 9 12 15 6"></polyline></svg>`
    btn.title = "收起目录栏"
    btn.setAttribute("aria-label", "收起目录栏")
  }
}

function setupStudyToolbar() {
  const article = document.querySelector("article")
  if (!article) return

  document.querySelectorAll(".chem-study-toolbar, .chem-edge-toggle").forEach((el) => el.remove())

  const savedCollapsed = localStorage.getItem(LEFT_KEY) === "true"
  applyLeftState(savedCollapsed)

  // Edge handle between left sidebar and main content
  const edgeBtn = document.createElement("button")
  edgeBtn.type = "button"
  edgeBtn.className = "chem-edge-toggle"
  positionEdgeHandle(edgeBtn)

  edgeBtn.addEventListener("click", () => {
    const collapsed = document.documentElement.getAttribute("data-left-collapsed") === "true"
    const next = !collapsed
    applyLeftState(next)
    localStorage.setItem(LEFT_KEY, next ? "true" : "false")
    positionEdgeHandle(edgeBtn)
  })

  document.body.appendChild(edgeBtn)

  const onResize = () => positionEdgeHandle(edgeBtn)
  window.addEventListener("resize", onResize)
  if ((window as unknown as { addCleanup?: (fn: () => void) => void }).addCleanup) {
    ;(window as unknown as { addCleanup: (fn: () => void) => void }).addCleanup(() => {
      window.removeEventListener("resize", onResize)
      edgeBtn.remove()
    })
  }

  // Answer toggle button for pages with collapsible callouts
  const callouts = Array.from(article.querySelectorAll<HTMLElement>(".callout.is-collapsible"))
  if (callouts.length > 0) {
    const toolbar = document.createElement("div")
    toolbar.className = "chem-study-toolbar"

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
    article.prepend(toolbar)
  }
}

document.addEventListener("nav", setupStudyToolbar)
if (document.readyState !== "loading") {
  setupStudyToolbar()
} else {
  document.addEventListener("DOMContentLoaded", setupStudyToolbar)
}
