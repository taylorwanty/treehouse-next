// Draft, not compiled. Treehouse Preview: a separate app that only shows the drafted screens
// with the prototype's made-up data. It has its own app id and name, asks for no network
// permission, and has no code that reaches the Mac, the agents or any account.
// How to use it: PREVIEW_APP.md, next to this folder in treehouse-next.

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose.compiler)
    alias(libs.plugins.kotlin.serialization)
}

// The drafts are compiled from where they sit in :app, by name, so the two cannot drift apart.
// Only the files listed in drafts.txt are taken: none of the real app's code comes along.
val draftFiles = file("drafts.txt").readLines().map { it.trim() }.filter { it.isNotEmpty() && !it.startsWith("#") }

val syncDrafts = tasks.register<Sync>("syncDrafts") {
    from(rootProject.file("app/src/main/java")) { include(draftFiles) }
    into(layout.buildDirectory.dir("drafts"))
}

android {
    namespace = "com.taylorwanty.treehouse.preview"
    compileSdk = 37
    buildToolsVersion = "37.0.0"

    defaultConfig {
        applicationId = "com.taylorwanty.treehouse.preview"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "preview"
    }

    sourceSets.getByName("main").java.directories.add("$projectDir/build/drafts")

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }
    buildFeatures {
        compose = true
    }
}

tasks.named("preBuild") { dependsOn(syncDrafts) }

dependencies {
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.tooling.preview)
    // Not debug-only here: opening a preview by name is what this app is for.
    implementation(libs.androidx.compose.ui.tooling)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.material.icons.extended)
    implementation(libs.kotlinx.serialization.json)
}
