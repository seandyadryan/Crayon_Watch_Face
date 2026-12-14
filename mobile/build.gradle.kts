plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.deploydulupulangnanti.craftwatch"
    compileSdk = 36

    defaultConfig {
        applicationId = namespace
        minSdk = 30
        targetSdk = 36
        versionCode = 100
        versionName = "1.0.0"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    sourceSets["main"].res.srcDir("../shared/res")
    sourceSets["main"].assets.srcDir("../docs")
}
kotlin.compilerOptions.jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)

apply(from = rootProject.file("gradle/release-signing.gradle"))
