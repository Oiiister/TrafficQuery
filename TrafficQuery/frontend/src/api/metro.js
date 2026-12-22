import http from './http'

/** 线路列表（含站数与前三站预览） */
export function getLines(params) {
  return http.get('/lines', { params })
}

/** 线路详情（含上行完整站序与换乘标注） */
export function getLineDetail(lineId) {
  return http.get(`/lines/${lineId}`)
}

/** 全部站点（下拉选择用） */
export function getStations(params) {
  return http.get('/stations', { params })
}

/** 路线查询：直达 / 一次换乘 / 多次换乘 */
export function planJourney(payload) {
  return http.post('/journey/plan', payload)
}

/** 我的查询历史 */
export function getHistory(params) {
  return http.get('/journey/history', { params })
}
