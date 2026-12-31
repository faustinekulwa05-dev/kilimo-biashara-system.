import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator, RefreshControl } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Messages() {
  const [messages, setMessages] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadMessages = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch('http://172.17.12.238:8000/messages', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (Array.isArray(data)) setMessages(data);
    } catch (error) {
      console.error('Hitilafu:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadMessages();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    loadMessages();
  };

  if (loading) {
    return <ActivityIndicator size="large" color="#2c7a2c" style={{ flex: 1 }} />;
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>💬 Ujumbe</Text>
      <FlatList
        data={messages}
        keyExtractor={(item) => item.message_id.toString()}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
        ListEmptyComponent={<Text style={styles.empty}>Hakuna ujumbe bado.</Text>}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.subject}>{item.subject}</Text>
            <Text style={styles.body}>{item.body}</Text>
            <Text style={styles.date}>{item.created_at}</Text>
          </View>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#e8f5e9',paddingTop:80 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 20 },
  card: { backgroundColor: 'white', padding: 15, borderRadius: 10, marginBottom: 10 },
  subject: { fontSize: 16, fontWeight: 'bold', color: '#1a1a2e' },
  body: { fontSize: 14, color: '#555', marginTop: 5 },
  date: { fontSize: 12, color: '#999', marginTop: 5 },
  empty: { textAlign: 'center', color: '#999', marginTop: 50 }
});