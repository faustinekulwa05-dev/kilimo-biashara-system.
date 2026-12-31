import React, { useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

export default function Reports() {
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [reportType, setReportType] = useState('');

  const loadReport = async (type: string) => {
    setLoading(true);
    setReportType(type);
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await fetch(`http://172.17.12.238:8000/reports/${type}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (response.ok) {
        setReport(data);
      } else {
        Alert.alert('Kosa', data.detail || 'Imeshindikana');
      }
    } catch (error) {
      Alert.alert('Hitilafu', 'Mtandao umefeli');
    } finally {
      setLoading(false);
    }
  };

  const renderTable = () => {
    if (!report || !report.data || report.data.length === 0) return null;
    
    const columns = Object.keys(report.data[0]);
    
    return (
      <ScrollView horizontal showsHorizontalScrollIndicator={true}>
        <View style={styles.table}>
          {/* HEADER */}
          <View style={styles.tableHeader}>
            {columns.map((col) => (
              <View key={col} style={styles.tableCellHeader}>
                <Text style={styles.headerText}>{col}</Text>
              </View>
            ))}
          </View>
          
          {/* ROWS */}
          {report.data.slice(0, 20).map((row: any, rowIndex: number) => (
            <View key={rowIndex} style={[styles.tableRow, rowIndex % 2 === 0 && styles.tableRowEven]}>
              {columns.map((col) => (
                <View key={col} style={styles.tableCell}>
                  <Text style={styles.cellText}>{String(row[col] ?? '-')}</Text>
                </View>
              ))}
            </View>
          ))}
        </View>
      </ScrollView>
    );
  };

  return (
    <ScrollView style={styles.container}>
      <Text style={styles.title}>📊 Ripoti</Text>

      <View style={styles.buttonRow}>
        <TouchableOpacity style={styles.reportBtn} onPress={() => loadReport('harvests')}>
          <Text style={styles.reportBtnText}>🌾 Mavuno</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.reportBtn} onPress={() => loadReport('loans')}>
          <Text style={styles.reportBtnText}>🏦 Mikopo</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.reportBtn} onPress={() => loadReport('escrow')}>
          <Text style={styles.reportBtnText}>💰 Escrow</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.reportBtn} onPress={() => loadReport('products')}>
          <Text style={styles.reportBtnText}>🏭 Bidhaa</Text>
        </TouchableOpacity>
      </View>

      {loading && <ActivityIndicator size="large" color="#2c7a2c" style={{ marginTop: 20 }} />}

      {report && !loading && (
        <View style={styles.reportCard}>
          <Text style={styles.reportTitle}>Ripoti: {report.report}</Text>
          <Text style={styles.reportCount}>Jumla: {report.total_records}</Text>
          {renderTable()}
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: '#e8f5e9', paddingTop: 70 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#2c7a2c', marginBottom: 20 },
  buttonRow: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  reportBtn: { width: '48%', backgroundColor: '#2c7a2c', padding: 15, borderRadius: 10, alignItems: 'center', marginBottom: 10 },
  reportBtnText: { color: 'white', fontWeight: 'bold', fontSize: 14 },
  reportCard: { backgroundColor: 'white', padding: 15, borderRadius: 15, marginTop: 20 },
  reportTitle: { fontSize: 18, fontWeight: 'bold', color: '#2c7a2c' },
  reportCount: { fontSize: 14, color: '#555', marginBottom: 15 },
  
  // JEDWALI
  table: { borderWidth: 1, borderColor: '#ddd', borderRadius: 8, overflow: 'hidden' },
  tableHeader: { flexDirection: 'row', backgroundColor: '#2c7a2c' },
  tableCellHeader: { padding: 10, minWidth: 100, justifyContent: 'center' },
  headerText: { color: 'white', fontWeight: 'bold', fontSize: 12 },
  tableRow: { flexDirection: 'row', borderTopWidth: 1, borderTopColor: '#eee' },
  tableRowEven: { backgroundColor: '#f9f9f9' },
  tableCell: { padding: 10, minWidth: 100, justifyContent: 'center' },
  cellText: { fontSize: 12, color: '#333' }
});