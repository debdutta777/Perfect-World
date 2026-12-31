#pragma once
#include "CityFrame.h"
#include <algorithm>
#include <cmath>
using int32=int;
#define UE_DOUBLE_TWO_PI 6.283185307179586476925286766559
struct FVector { double X,Y,Z; FVector(double x,double y,double z):X(x),Y(y),Z(z){} FVector operator-() const {return {-X,-Y,-Z};} };
struct FMath {
 static double Sin(double a){return std::sin(a);} static double Cos(double a){return std::cos(a);} static double Asin(double a){return std::asin(a);}
 static double Atan2(double a,double b){return std::atan2(a,b);} static double Fmod(double a,double b){return std::fmod(a,b);}
 static double Clamp(double v,double a,double b){return std::clamp(v,a,b);} static double DegreesToRadians(double d){return d*3.14159265358979323846/180;}
 static double RadiansToDegrees(double d){return d*180/3.14159265358979323846;}
 static double SmoothStep(double a,double b,double x){ if(x<a) return 0; if(x>=b) return 1; const double t=(x-a)/(b-a); return t*t*(3-2*t);}
 static float Lerp(float a,float b,float t){return a+t*(b-a);} };
