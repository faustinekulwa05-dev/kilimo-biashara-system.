import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator, RefreshControl } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Groups() {
  const [groups, setGroups] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadGroups = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/groups', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (Array.isArray(data)) setGroups(data);
    } catch (error) {
      console.error('Hitilafu:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadGroups();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    loadGroups();
  };

  if (loading) {
    return <ActivityIndicator size="large" color="#2c7a2c" style={{ flex: 1 }} />;
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>👨‍🌾 Vikundi</Text>
      <FlatList
        data={groups}
        keyExtractor={(item) => item.group_id.toString()}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.name}>{item.group_name}</Text>
            <Text style={styles.info}>📍 {item.district}, {item.ward}</Text>
            <Text style={styles.info}>ID: {item.group_id}</Text>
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
  name: { fontSize: 18, fontWeight: 'bold', color: '#1a1a2e' },
  info: { fontSize: 14, color: '#555', marginTop: 5 }
});