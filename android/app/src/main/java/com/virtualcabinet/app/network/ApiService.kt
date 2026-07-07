package com.virtualcabinet.app.network

import com.virtualcabinet.app.model.*
import retrofit2.http.*

interface ApiService {

    @POST("api/devices/register")
    suspend fun registerDevice(@Body body: DeviceRegisterRequest): DeviceRegisterResponse

    @POST("api/auth/login")
    suspend fun login(@Body body: LoginRequest): LoginResponse

    @POST("api/auth/logout")
    suspend fun logout(@Body body: LogoutRequest): LogoutResponse

    @GET("api/auth/session/{serial}")
    suspend fun getActiveSession(@Path("serial") serial: String): ActiveSessionResponse

    @POST("api/devices/unplugged")
    suspend fun deviceUnplugged(@Body body: DeviceRegisterRequest): retrofit2.Response<Unit>

    @POST("api/devices/heartbeat")
    suspend fun heartbeat(@Body body: DeviceRegisterRequest): retrofit2.Response<Unit>

    @POST("api/devices/locations")
    suspend fun sendLocations(@Body body: DeviceLocationBatchRequest): DeviceLocationBatchResponse
}
