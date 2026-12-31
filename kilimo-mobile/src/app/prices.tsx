import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator, RefreshControl } from 'react-native';

export default function Prices() {
  const [prices, setPrices] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadPrices = async () => {
    try {
      const response = await fetch('http://172.17.12.238:8000/prices');
      const data = await response.json();
      setPrices(data);
    } catch (error) {
      console.error('Hitilafu:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadPrices();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    loadPrices();
  };

  if (loading) {
    return <ActivityIndicator size="large" color="#2c7a2c" style={{ flex: 1 }} />;
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>📈 Bei za Soko</Text>
      <FlatList
        data={prices}
        keyExtractor={(item, index) => index.toString()}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.crop}>{item.crop_type}</Text>
            <Text style={styles.price}>TZS {item.price_per_kg}/kg</Text>
            <Text style={styles.location}>📍 {item.market_location}</Text>
          </View>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#e8f5e9',paddingTop:80 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 20 },
  card: { backgroundColor: 'white', padding: 20, borderRadius: 15, marginBottom: 15, shadowColor: '#000', shadowOpacity: 0.1, shadowRadius: 5, elevation: 3 },
  crop: { fontSize: 18, fontWeight: 'bold', color: '#1a1a2e' },
  price: { fontSize: 20, fontWeight: 'bold', color: '#2c7a2c', marginVertical: 5 },
  location: { fontSize: 14, color: '#555' }
});