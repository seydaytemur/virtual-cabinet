package com.virtualcabinet.app.network

import android.content.Context
import com.virtualcabinet.app.util.Config
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object RetrofitClient {

    private var api: ApiService? = null
    private var currentBaseUrl: String? = null

    fun getApi(context: Context): ApiService {
        val baseUrl = Config.getBaseUrl(context.applicationContext)
        val cached = api
        if (cached != null && baseUrl == currentBaseUrl) {
            return cached
        }

        val created = Retrofit.Builder()
            .baseUrl(baseUrl)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ApiService::class.java)

        api = created
        currentBaseUrl = baseUrl
        return created
    }
}
