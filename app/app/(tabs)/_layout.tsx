import { Tabs } from "expo-router";
import React from "react";
import { Platform } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { palette } from "../../src/components/ui";

export default function TabsLayout() {
  const insets = useSafeAreaInsets();
  const padBottom = Math.max(insets.bottom, Platform.OS === "ios" ? 10 : 8);

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        /** Keeps each tab scene bounded so the tab bar stays visible (not pushed below content). */
        sceneContainerStyle: { flex: 1, backgroundColor: "#000000" },
        tabBarStyle: {
          backgroundColor: "#050505",
          borderTopWidth: 1,
          borderTopColor: "rgba(255,255,255,0.10)",
          paddingBottom: padBottom,
          paddingTop: 6,
          minHeight: 52 + padBottom,
        },
        tabBarActiveTintColor: palette.emerald,
        tabBarInactiveTintColor: "rgba(255,255,255,0.55)",
        tabBarShowLabel: true,
        tabBarLabelStyle: {
          fontWeight: "800",
          fontSize: 11,
        },
        tabBarIconStyle: { marginTop: 2 },
      }}
    >
      <Tabs.Screen
        name="dashboard"
        options={{
          title: "Dashboard",
          tabBarIcon: ({ color, size, focused }) => (
            <Ionicons name={focused ? "grid" : "grid-outline"} size={size ?? 22} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="live"
        options={{
          href: null,
          title: "Live",
        }}
      />
      <Tabs.Screen
        name="settings"
        options={{
          title: "Settings",
          tabBarIcon: ({ color, size, focused }) => (
            <Ionicons name={focused ? "settings" : "settings-outline"} size={size ?? 22} color={color} />
          ),
        }}
      />
    </Tabs>
  );
}

