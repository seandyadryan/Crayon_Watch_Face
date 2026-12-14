package com.deploydulupulangnanti.craftwatch

import android.app.Activity
import android.app.AlertDialog
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Outline
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.net.Uri
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.ViewOutlineProvider
import android.view.WindowInsets
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextClock
import android.widget.TextView
import kotlin.math.roundToInt

private val ink = Color.rgb(16, 23, 21)
private val panel = Color.rgb(25, 35, 30)
private val card = Color.rgb(30, 41, 35)
private val border = Color.rgb(54, 70, 59)
private val text = Color.rgb(246, 249, 236)
private val muted = Color.rgb(175, 195, 180)
private val lime = Color.rgb(214, 246, 142)

private data class World(val name: String, val category: String, val description: String, val accent: Int, val art: Int)

class MainActivity : Activity() {
    private val preferences by lazy { getSharedPreferences("catalogue", MODE_PRIVATE) }
    private lateinit var worlds: List<World>
    private lateinit var scroll: ScrollView
    private lateinit var hero: LinearLayout
    private lateinit var catalog: LinearLayout
    private lateinit var filters: LinearLayout
    private lateinit var grid: LinearLayout
    private lateinit var count: TextView
    private var selected = 0
    private var category = "All worlds"
    private var ambient = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.setDecorFitsSystemWindows(false)
        window.isNavigationBarContrastEnforced = false
        worlds = worldCatalogue()
        selected = preferences.getInt("world", 0).coerceIn(worlds.indices)
        category = savedInstanceState?.getString("category") ?: "All worlds"
        ambient = savedInstanceState?.getBoolean("ambient") ?: preferences.getBoolean("ambient", false)
        val page = column().apply { setBackgroundColor(ink) }
        scroll = ScrollView(this).apply {
            isVerticalScrollBarEnabled = false
        }
        page.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(page)
        page.setOnApplyWindowInsetsListener { view, insets ->
            val bars = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout())
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            insets
        }

        val content = column().apply {
            val wide = resources.configuration.screenWidthDp >= 760
            val margin = dp(if (wide) 28 else 16)
            setPadding(margin, dp(12), margin, dp(24))
        }
        scroll.addView(content, ViewGroup.LayoutParams(-1, -2))
        content.addView(header())
        hero = column().apply { background = rounded(panel, 24, border) }
        catalog = column()
        if (resources.configuration.screenWidthDp >= 760) {
            content.addView(LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                addView(hero, LinearLayout.LayoutParams(0, -2, 0.96f).apply { marginEnd = dp(18) })
                addView(catalog, LinearLayout.LayoutParams(0, -2, 1.34f))
            }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(18) })
        } else {
            content.addView(hero, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(14) })
            content.addView(catalog, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(20) })
        }
        content.addView(action("Privacy policy", muted, panel, ::showPrivacy),
            LinearLayout.LayoutParams(-2, -2).apply { topMargin = dp(14) })
        buildCatalogue()
        updateHero()
        updateGrid()
        savedInstanceState?.let { scroll.post { scroll.scrollTo(0, it.getInt("scroll")) } }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        outState.putString("category", category)
        outState.putBoolean("ambient", ambient)
        outState.putInt("scroll", scroll.scrollY)
    }

    private fun header() = LinearLayout(this).apply {
        gravity = Gravity.CENTER_VERTICAL
        addView(ImageView(context).apply {
            setImageResource(R.drawable.app_icon)
            importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
        }, LinearLayout.LayoutParams(dp(38), dp(38)).apply { marginEnd = dp(9) })
        addView(label("Craft Watch Face", 21, text, bold = true).apply {
            isAccessibilityHeading = true
        }, LinearLayout.LayoutParams(0, -2, 1f))
        addView(action("Set up", lime, Color.rgb(43, 57, 36), { showSetup() }))
    }

    private fun updateHero() {
        val world = worlds[selected]
        hero.removeAllViews()
        hero.setPadding(dp(16), dp(12), dp(16), dp(15))
        val tabs = LinearLayout(this).apply {
            gravity = Gravity.CENTER_VERTICAL
            addView(label("On-watch preview", 13, muted), LinearLayout.LayoutParams(0, -2, 1f))
            previewMode("Live", false)
            previewMode("Always-on", true)
        }
        hero.addView(tabs)
        val compactWidth = resources.configuration.screenWidthDp
        val watchSize = when {
            compactWidth >= 950 -> 246
            compactWidth >= 760 -> 218
            compactWidth >= 570 -> 222
            else -> (compactWidth - 94).coerceIn(150, 214)
        }
        val bezel = FrameLayout(this).apply {
            background = rounded(Color.rgb(10, 15, 15), 500, world.accent)
            setPadding(dp(5), dp(5), dp(5), dp(5))
            addView(dial(world, preview = true, diameter = watchSize - 10), FrameLayout.LayoutParams(-1, -1))
            contentDescription = if (ambient) "${world.name}, always-on preview" else "${world.name}, live watch preview"
        }
        hero.addView(bezel, LinearLayout.LayoutParams(dp(watchSize), dp(watchSize)).apply {
            gravity = Gravity.CENTER_HORIZONTAL
            topMargin = dp(10)
            bottomMargin = dp(11)
        })
        hero.addView(label(world.category.uppercase(), 11, world.accent, bold = true).apply { letterSpacing = 0.10f })
        hero.addView(label(world.name, 24, text, bold = true).apply { isAccessibilityHeading = true })
        hero.addView(label(world.description, 13, muted), LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(3) })
    }

    private fun LinearLayout.previewMode(title: String, isAmbient: Boolean) {
        val active = ambient == isAmbient
        addView(action(title, if (active) ink else muted, if (active) lime else card, {
            ambient = isAmbient
            preferences.edit().putBoolean("ambient", ambient).apply()
            updateHero()
        }).apply { isSelected = active }, LinearLayout.LayoutParams(-2, -2).apply { marginStart = dp(5) })
    }

    private fun buildCatalogue() {
        catalog.addView(LinearLayout(this).apply {
            gravity = Gravity.BOTTOM
            addView(label("World collection", 22, text, bold = true).apply { isAccessibilityHeading = true },
                LinearLayout.LayoutParams(0, -2, 1f))
            count = label("", 13, muted)
            addView(count)
        })
        filters = LinearLayout(this)
        catalog.addView(HorizontalScrollView(this).apply {
            isHorizontalScrollBarEnabled = false
            addView(filters)
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(7); bottomMargin = dp(7) })
        grid = column()
        catalog.addView(grid)
        updateFilters()
    }

    private fun updateFilters() {
        filters.removeAllViews()
        for (item in listOf("All worlds") + worlds.map { it.category }.distinct()) {
            val active = item == category
            filters.addView(action(item, if (active) ink else muted, if (active) lime else card, {
                category = item
                updateFilters()
                updateGrid()
            }).apply { isSelected = active }, LinearLayout.LayoutParams(-2, -2).apply { marginEnd = dp(5) })
        }
    }

    private fun updateGrid() {
        grid.removeAllViews()
        val items = worlds.indices.filter { category == "All worlds" || worlds[it].category == category }
        count.text = "${items.size} worlds"
        val columns = when (resources.configuration.screenWidthDp) {
            in 570..759 -> 4
            in 760..1099 -> 3
            in 1100..Int.MAX_VALUE -> 4
            else -> 2
        }
        val tileDial = if (columns == 2) 86 else 70
        for (group in items.chunked(columns)) {
            grid.addView(LinearLayout(this).apply {
                for (slot in 0 until columns) {
                    val index = group.getOrNull(slot)
                    val tile = if (index == null) View(context) else worldTile(index, tileDial)
                    addView(tile, LinearLayout.LayoutParams(0, -1, 1f).apply {
                        if (slot != columns - 1) marginEnd = dp(6)
                    })
                }
                isBaselineAligned = false
            }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
        }
    }

    private fun worldTile(index: Int, diameter: Int): LinearLayout {
        val world = worlds[index]
        val active = index == selected
        return column().apply {
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(dp(5), dp(9), dp(5), dp(8))
            background = clickable(rounded(card, 15, if (active) world.accent else border))
            isSelected = active
            isFocusable = true
            contentDescription = world.name
            addView(dial(world, preview = false, diameter = diameter), LinearLayout.LayoutParams(dp(diameter), dp(diameter)))
            addView(label(world.name, 13, if (active) world.accent else text, bold = true).apply {
                gravity = Gravity.CENTER
                importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
            }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
            setOnClickListener {
                selected = index
                preferences.edit().putInt("world", index).apply()
                updateHero()
                updateGrid()
                scroll.smoothScrollTo(0, 0)
                hero.announceForAccessibility("${world.name} selected")
            }
        }
    }

    private fun dial(world: World, preview: Boolean, diameter: Int) = FrameLayout(this).apply {
        background = rounded(Color.BLACK, 500)
        outlineProvider = object : ViewOutlineProvider() {
            override fun getOutline(view: View, outline: Outline) {
                outline.setOval(0, 0, view.width, view.height)
            }
        }
        clipToOutline = true
        val isAmbient = preview && ambient
        if (!isAmbient) {
            addView(ImageView(context).apply {
                setImageResource(world.art)
                scaleType = ImageView.ScaleType.CENTER_CROP
            }, FrameLayout.LayoutParams(-1, -1))
        }
        addView(TextClock(context).apply {
            gravity = Gravity.CENTER
            textSize = diameter * if (isAmbient) 0.15f else 0.178f
            setTextColor(if (isAmbient) Color.rgb(176, 184, 189) else Color.rgb(255, 248, 237))
            typeface = Typeface.create("sans-serif", Typeface.BOLD)
            format12Hour = "hh:mm"
            format24Hour = "HH:mm"
        }, FrameLayout.LayoutParams(-1, dp(diameter / 4), Gravity.TOP).apply {
            topMargin = dp((diameter * if (isAmbient) 0.375 else 0.656).roundToInt())
        })
        importantForAccessibility = if (preview) View.IMPORTANT_FOR_ACCESSIBILITY_AUTO else View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS
    }

    private fun showSetup() {
        AlertDialog.Builder(this)
            .setTitle("Set up on your watch")
            .setMessage(
                "1. Open Google Play on your Wear OS 4 or newer watch and install Craft Watch Face.\n\n" +
                    "2. Touch and hold your watch face, then add Craft Watch Face to the carousel.\n\n" +
                    "3. Open Customize, choose World, and select a scene. Changes in this phone catalogue are previews."
            )
            .setNegativeButton("Done", null)
            .setPositiveButton("Open Google Play") { _, _ ->
                val packageId = packageName
                try {
                    startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=$packageId")))
                } catch (_: ActivityNotFoundException) {
                    try {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=$packageId")))
                    } catch (_: ActivityNotFoundException) {
                        AlertDialog.Builder(this).setMessage("Search for Craft Watch Face in Google Play on your watch.")
                            .setPositiveButton("Done", null).show()
                    }
                }
            }.show()
    }

    private fun showPrivacy() {
        val policy = WebView(this).apply {
            setBackgroundColor(ink)
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    if (request.url.scheme == "mailto") {
                        try {
                            startActivity(Intent(Intent.ACTION_SENDTO, request.url))
                        } catch (_: ActivityNotFoundException) {
                            AlertDialog.Builder(this@MainActivity)
                                .setMessage("Support email: seandyadryan2@gmail.com")
                                .setPositiveButton("Done", null).show()
                        }
                    }
                    return true
                }
            }
            loadUrl("file:///android_asset/index.html")
        }
        AlertDialog.Builder(this).setView(policy).setPositiveButton("Done", null)
            .create().apply { setOnDismissListener { policy.destroy() } }.show()
    }

    private fun column() = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }

    private fun label(value: String, size: Int, color: Int, bold: Boolean = false) = TextView(this).apply {
        text = value
        textSize = size.toFloat()
        setTextColor(color)
        typeface = Typeface.create("sans-serif", if (bold) Typeface.BOLD else Typeface.NORMAL)
    }

    private fun action(value: String, foreground: Int, fill: Int, onClick: () -> Unit) =
        label(value, 13, foreground, bold = true).apply {
            minHeight = dp(48)
            setPadding(dp(10), 0, dp(10), 0)
            gravity = Gravity.CENTER
            background = clickable(rounded(fill, 12))
            isFocusable = true
            setOnClickListener { onClick() }
        }

    private fun rounded(fill: Int, radius: Int, stroke: Int? = null) = GradientDrawable().apply {
        setColor(fill)
        cornerRadius = dp(radius).toFloat()
        stroke?.let { setStroke(dp(1), it) }
    }

    private fun clickable(shape: GradientDrawable) =
        RippleDrawable(ColorStateList.valueOf(0x33e5ffbd), shape, null)

    private fun dp(value: Int) = (value * resources.displayMetrics.density).roundToInt()

    private fun worldCatalogue(): List<World> {
        val art = intArrayOf(
            R.drawable.world_01, R.drawable.world_02, R.drawable.world_03, R.drawable.world_04,
            R.drawable.world_05, R.drawable.world_06, R.drawable.world_07, R.drawable.world_08,
            R.drawable.world_09, R.drawable.world_10, R.drawable.world_11, R.drawable.world_12,
            R.drawable.world_13, R.drawable.world_14, R.drawable.world_15, R.drawable.world_16,
            R.drawable.world_17, R.drawable.world_18, R.drawable.world_19, R.drawable.world_20,
        )
        val names = resources.getStringArray(R.array.world_names)
        val categories = resources.getStringArray(R.array.world_categories)
        val descriptions = resources.getStringArray(R.array.world_descriptions)
        val accents = resources.getStringArray(R.array.world_accents)
        return art.indices.map { World(names[it], categories[it], descriptions[it], Color.parseColor(accents[it]), art[it]) }
    }
}
