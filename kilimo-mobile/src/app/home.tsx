import React, { useState, useEffect } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, ScrollView, SafeAreaView, ActivityIndicator } from 'react-native';
import { useRouter } from 'expo-router';
import { Alert } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';



export default function Home() {
  const router = useRouter();
  const [stats, setStats] = useState<any>(null);
  const [prices, setPrices] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [role, setRole] = useState('');

  useEffect(() => {
    AsyncStorage.getItem('role').then(r => setRole(r || ''));
    loadData();
  }, []);
  const handleLogout = async () => {
  await AsyncStorage.removeItem('token');
  await AsyncStorage.removeItem('role');
  router.replace('/');
};

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const response = await fetch('http://172.17.12.238:8000/prices');
      const pricesData = await response.json();
      setPrices(pricesData);
    } catch (error) {
      console.error('Hitilafu:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <ActivityIndicator size="large" color="#2c7a2c" style={{ flex: 1 }} />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.container}>
        {/* HEADER */}
        <View style={styles.header}>
        <View>
          <Text style={styles.greeting}>🌱 AgriNet</Text>
           <Text style={styles.subtitle}>Karibu, Mkulima!</Text>
        </View>
           <TouchableOpacity onPress={handleLogout} style={styles.logoutBtn}>
            <Text style={styles.logoutText}>Toka</Text>
           </TouchableOpacity>
</View>

        {/* KADI KUU */}
        <View style={styles.mainCard}>
          <Text style={styles.cardTitle}>Mavuno Yangu</Text>
          <Text style={styles.cardValue}>{stats?.harvests || 0}</Text>
          <Text style={styles.cardSub}>Jumla ya Mavuno</Text>
        </View>

        {/* MENU GRID */}
        <View style={styles.grid}>
           {(role === 'farmer' || role === 'admin') && (
          <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/harvests')}>
            <Text style={styles.menuIcon}>🌾</Text>
            <Text style={styles.menuText}>Sajili Mavuno</Text>
          </TouchableOpacity>
           )}

          <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/prices')}>
            <Text style={styles.menuIcon}>📈</Text>
            <Text style={styles.menuText}>Bei za Soko</Text>
          </TouchableOpacity>

          
          {(role === 'farmer' || role === 'admin') && (

          <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/loans')}>
            <Text style={styles.menuIcon}>🏦</Text>
            <Text style={styles.menuText}>Mikopo</Text>
          </TouchableOpacity>
            )}

          {(role === 'farmer' || role === 'admin') && (
          <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/insurance')}>
            <Text style={styles.menuIcon}>🛡️</Text>
            <Text style={styles.menuText}>Bima</Text>
          </TouchableOpacity>
          )}

          <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/groups')}>
            <Text style={styles.menuIcon}>👨‍🌾</Text>
            <Text style={styles.menuText}>Vikundi</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/messages')}>
            <Text style={styles.menuIcon}>💬</Text>
            <Text style={styles.menuText}>Ujumbe</Text>
          </TouchableOpacity>


          {/* Kadi ya Mashamba — Farmer na Extension Officer */}
         {(role === 'farmer' || role === 'extension_officer' || role === 'admin') && (
         <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/farms')}>
           <Text style={styles.menuIcon}>🌍</Text>
           <Text style={styles.menuText}>Mashamba</Text>
          </TouchableOpacity>
      )}

       {/* Kadi ya Mikataba — Buyer na Admin */}
      {(role === 'buyer' || role === 'admin') && (
      <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/contracts')}>
          <Text style={styles.menuIcon}>📄</Text>
          <Text style={styles.menuText}>Mikataba</Text>
        </TouchableOpacity>
        )}


        {role === 'admin' && (
       <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/reports')}>
           <Text style={styles.menuIcon}>📊</Text>
          <Text style={styles.menuText}>Ripoti</Text>
         </TouchableOpacity>
         )}
       </View>

        {/* BEI ZA SOKO */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>📈 Bei za Soko</Text>
          {prices.slice(0, 3).map((p, index) => (
            <View key={index} style={styles.priceRow}>
              <Text style={styles.priceCrop}>{p.crop_type}</Text>
              <Text style={styles.priceValue}>TZS {p.price_per_kg}/kg</Text>
            </View>
          ))}

          {(role === 'extension_officer' || role === 'admin') && (
          <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/register-farm')}>
               <Text style={styles.menuIcon}>🌍</Text>
               <Text style={styles.menuText}>Sajili Shamba</Text>
         </TouchableOpacity>
         
         )}



         {(role === 'extension_officer' || role === 'admin') && (
         <TouchableOpacity style={styles.menuCard} onPress={() => router.push('/upload-image')}>
          <Text style={styles.menuIcon}>📸</Text>
        <Text style={styles.menuText}>Pakia Picha</Text>
        </TouchableOpacity>
)}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#e8f5e9',paddingTop:90 },
  container: { padding: 20 },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 },
  logoutBtn: { backgroundColor: '#e74c3c', paddingHorizontal: 15, paddingVertical: 8, borderRadius: 8 },
  logoutText: { color: 'white', fontWeight: 'bold', fontSize: 14 },
  greeting: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c' },
  subtitle: { fontSize: 16, color: '#555' },
  mainCard: { backgroundColor: '#2c7a2c', padding: 25, borderRadius: 20, marginBottom: 20, shadowColor: '#000', shadowOpacity: 0.2, shadowRadius: 10, elevation: 5 },
  cardTitle: { color: '#c8e6c9', fontSize: 14 },
  cardValue: { color: 'white', fontSize: 36, fontWeight: 'bold', marginVertical: 5 },
  cardSub: { color: '#c8e6c9', fontSize: 12 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  menuCard: { width: '48%', backgroundColor: 'white', padding: 20, borderRadius: 15, marginBottom: 15, alignItems: 'center', shadowColor: '#000', shadowOpacity: 0.1, shadowRadius: 5, elevation: 3 },
  menuIcon: { fontSize: 30, marginBottom: 10 },
  menuText: { fontSize: 14, fontWeight: 'bold', color: '#1a1a2e' },
  section: { backgroundColor: 'white', padding: 20, borderRadius: 15, marginTop: 10 },
  sectionTitle: { fontSize: 16, fontWeight: 'bold', color: '#1a1a2e', marginBottom: 10 },
  priceRow: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: '#e0e0e0' },
  priceCrop: { fontSize: 14, color: '#555' },
  priceValue: { fontSize: 14, fontWeight: 'bold', color: '#2c7a2c' }
});