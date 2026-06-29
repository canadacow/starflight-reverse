#pragma once
// Lean stub for Diligent's BasicMath.hpp. call.cpp does `using namespace
// Diligent;` and uses float3 (ToAlbedoWithIndex: float3(...) / 255.0f).
#include <cmath>

namespace Diligent {

template <typename T> struct vec2_t { T x{}, y{}; vec2_t() {} vec2_t(T a, T b):x(a),y(b){} };
template <typename T> struct vec3_t {
    T x{}, y{}, z{};
    vec3_t() {}
    vec3_t(T a, T b, T c) : x(a), y(b), z(c) {}
    vec3_t operator*(T s) const { return vec3_t(x*s, y*s, z*s); }
    vec3_t operator/(T s) const { return vec3_t(x/s, y/s, z/s); }
    vec3_t operator+(const vec3_t& o) const { return vec3_t(x+o.x, y+o.y, z+o.z); }
    vec3_t operator-(const vec3_t& o) const { return vec3_t(x-o.x, y-o.y, z-o.z); }
};
template <typename T> struct vec4_t { T x{}, y{}, z{}, w{}; vec4_t() {} vec4_t(T a,T b,T c,T d):x(a),y(b),z(c),w(d){} };

using float2 = vec2_t<float>;
using float3 = vec3_t<float>;
using float4 = vec4_t<float>;

} // namespace Diligent
