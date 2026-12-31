import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator, RefreshControl } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Contracts() {
  const [contracts, setContracts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadContracts = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/contracts', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (Array.isArray(data)) setContracts(data);
    } catch (error) {
      console.error('Hitilafu:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadContracts();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    loadContracts();
  };

  if (loading) {
    return <ActivityIndicator size="large" color="#2c7a2c" style={{ flex: 1 }} />;
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>📄 Mikataba</Text>
      <FlatList
        data={contracts}
        keyExtractor={(item) => item.contract_id.toString()}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
        ListEmptyComponent={<Text style={styles.empty}>Hakuna mikataba bado.</Text>}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.crop}>{item.crop_type}</Text>
            <Text style={styles.info}>Kiasi: {item.quantity_kg} kg | Bei: TZS {item.price_per_kg}/kg</Text>
            <Text style={styles.total}>Jumla: TZS {item.total_amount}</Text>
            <Text style={styles.status}>Hali: {item.status}</Text>
          </View>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#e8f5e9', paddingTop: 40 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 20 },
  card: { backgroundColor: 'white', padding: 20, borderRadius: 15, marginBottom: 15, shadowColor: '#000', shadowOpacity: 0.1, shadowRadius: 5, elevation: 3 },
  crop: { fontSize: 18, fontWeight: 'bold', color: '#1a1a2e' },
  info: { fontSize: 14, color: '#555', marginTop: 5 },
  total: { fontSize: 16, fontWeight: 'bold', color: '#2c7a2c', marginTop: 5 },
  status: { fontSize: 12, fontWeight: 'bold', marginTop: 5 },
  empty: { textAlign: 'center', color: '#999', marginTop: 50 }
});