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

/** 我收藏的方案 */
export function getFavoritePlans() {
  return http.get('/favorites/plans')
}

/** 收藏一条方案（幂等） */
export function addFavoritePlan(payload) {
  return http.post('/favorites/plans', payload)
}

/** 取消收藏方案 */
export function removeFavoritePlan(favoriteId) {
  return http.delete(`/favorites/plans/${favoriteId}`)
}

/** 整张线网（站点坐标 + 线路 + 虚拟换乘），画地铁图用 */
export function getNetwork() {
  return http.get('/lines/network')
}

/** 管理员：站点列表（包含停用站） */
export function getAdminStations(params) {
  return http.get('/admin/stations', { params })
}

/** 管理员：新增站点 */
export function createStation(payload) {
  return http.post('/admin/stations', payload)
}

/** 管理员：编辑站点（含改名） */
export function updateStation(stationId, payload) {
  return http.put(`/admin/stations/${stationId}`, payload)
}

/** 管理员：停用或启用站点 */
export function setStationStatus(stationId, status) {
  return http.patch(`/admin/stations/${stationId}/status`, { status })
}

/** 管理员：删除站点 */
export function deleteStation(stationId) {
  return http.delete(`/admin/stations/${stationId}`)
}

/** 管理员：数据概览统计 */
export function getAdminOverview() {
  return http.get('/admin/stats/overview')
}

/** 管理员：用户列表 */
export function getAdminUsers(params) {
  return http.get('/admin/users', { params })
}

/** 管理员：启用或禁用用户 */
export function setUserStatus(userId, status) {
  return http.patch(`/admin/users/${userId}/status`, { status })
}

/** 管理员：重置用户密码 */
export function resetUserPassword(userId, newPassword) {
  return http.post(`/admin/users/${userId}/reset-password`, { new_password: newPassword })
}

/** 当前用户修改密码 */
export function changeOwnPassword(payload) {
  return http.post('/users/me/password', payload)
}

/** 管理员：换乘列表 */
export function getAdminTransfers(params) {
  return http.get('/admin/transfers', { params })
}

/** 管理员：新增出站虚拟换乘 */
export function createTransfer(payload) {
  return http.post('/admin/transfers', payload)
}

/** 管理员：修改换乘步行分钟 */
export function updateTransfer(transferId, payload) {
  return http.put(`/admin/transfers/${transferId}`, payload)
}

/** 管理员：删除换乘关系 */
export function deleteTransfer(transferId) {
  return http.delete(`/admin/transfers/${transferId}`)
}

/** 管理员：线路列表 */
export function getAdminLines(params) {
  return http.get('/admin/lines', { params })
}

/** 管理员：新增线路 */
export function createLine(payload) {
  return http.post('/admin/lines', payload)
}

/** 管理员：编辑线路基本信息 */
export function updateLine(lineId, payload) {
  return http.put(`/admin/lines/${lineId}`, payload)
}

/** 管理员：停运或启用线路 */
export function setLineStatus(lineId, status) {
  return http.patch(`/admin/lines/${lineId}/status`, { status })
}

/** 管理员：删除线路 */
export function deleteLine(lineId) {
  return http.delete(`/admin/lines/${lineId}`)
}

/** 管理员：获取线路站序 */
export function getLineStations(lineId) {
  return http.get(`/admin/lines/${lineId}/stations`)
}

/** 管理员：保存线路站序 */
export function saveLineStations(lineId, stationIds) {
  return http.put(`/admin/lines/${lineId}/stations`, { station_ids: stationIds })
}

/** 管理员：导入完整线路 */
export function importLine(formData) {
  return http.post('/admin/lines/import', formData)
}

/** 管理员：下载线路导入模板 */
export function getLineImportTemplate() {
  return http.get('/admin/lines/import-template', { responseType: 'blob' })
}
