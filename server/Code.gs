/**
 * 편의점 근무자 관리 앱 (v1.1.0) - 구글 드라이브 & 스프레드시트 무료 서버 (Apps Script)
 *
 * [설치 및 업데이트 방법]
 * 1. 새 구글 스프레드시트를 생성하거나 기존 시트를 엽니다.
 * 2. 상단 메뉴 [확장 프로그램] -> [Apps Script] 클릭.
 * 3. 기존 코드를 지우고 이 파일의 전체 코드를 붙여넣은 뒤 저장합니다.
 * 4. 상단 [배포] -> [새 배포] (또는 [배포 관리]에서 새 버전) -> 유형: [웹 앱] 선택.
 *    - 실행 주체: 나
 *    - 액세스 권한: 모든 사용자
 * 5. 배포 후 발급된 [웹 앱 URL]을 앱의 [구글 드라이브 연동] 화면에 입력합니다.
 */

const SHEET_SCHEMA = {
  Users: ["id", "name", "pin", "role", "defaultShift", "active"],
  Tasks: ["id", "shift", "time", "title", "requirePhoto"],
  Attendance: ["id", "date", "dayOfWeek", "workerName", "type", "subTarget", "clockIn", "clockOut", "hours", "note"],
  Checklist_Log: ["id", "date", "shift", "taskId", "taskTitle", "done", "doneTime", "workerName", "photoUrl"],
  Rules: ["id", "category", "title", "content", "order", "updatedAt"],
  Shelves: ["id", "name", "imageUrl", "products", "memo"],
  Handover: ["id", "createdAt", "author", "type", "content", "confirmedBy"]
};

const ROOT_FOLDER_NAME = "편의점관리_사진";

function initSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  Object.keys(SHEET_SCHEMA).forEach(function(sheetName) {
    let sheet = ss.getSheetByName(sheetName);
    if (!sheet) {
      sheet = ss.insertSheet(sheetName);
      sheet.appendRow(SHEET_SCHEMA[sheetName]);
      sheet.setFrozenRows(1);
    }
  });
  return ss;
}

function getOrCreateFolder(parent, name) {
  const folders = parent.getFoldersByName(name);
  if (folders.hasNext()) return folders.next();
  return parent.createFolder(name);
}

function saveBase64ImageToDrive(base64Data, fileName, subFolderName) {
  const root = getOrCreateFolder(DriveApp.getRootFolder(), ROOT_FOLDER_NAME);
  const sub = getOrCreateFolder(root, subFolderName);
  const cleanBase64 = base64Data.indexOf(",") > -1 ? base64Data.split(",")[1] : base64Data;
  const bytes = Utilities.base64Decode(cleanBase64);
  const blob = Utilities.newBlob(bytes, "image/jpeg", fileName);
  const file = sub.createFile(blob);
  file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  return "https://drive.google.com/uc?export=view&id=" + file.getId();
}

function readSheetAsObjects(ss, sheetName) {
  const sheet = ss.getSheetByName(sheetName);
  if (!sheet) return [];
  const data = sheet.getDataRange().getValues();
  if (data.length <= 1) return [];
  const headers = data[0];
  return data.slice(1).map(function(row) {
    const obj = {};
    headers.forEach(function(h, idx) {
      obj[h] = row[idx];
    });
    return obj;
  });
}

function doGet(e) {
  try {
    const ss = initSheets();
    const payload = {
      status: "ok",
      timestamp: new Date().toISOString(),
      Users: readSheetAsObjects(ss, "Users"),
      Tasks: readSheetAsObjects(ss, "Tasks"),
      Attendance: readSheetAsObjects(ss, "Attendance"),
      Checklist_Log: readSheetAsObjects(ss, "Checklist_Log"),
      Rules: readSheetAsObjects(ss, "Rules"),
      Shelves: readSheetAsObjects(ss, "Shelves"),
      Handover: readSheetAsObjects(ss, "Handover")
    };
    return ContentService.createTextOutput(JSON.stringify(payload))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ status: "error", message: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

function doPost(e) {
  try {
    const ss = initSheets();
    const body = JSON.parse(e.postData.contents);
    const action = body.action;

    if (action === "uploadPhoto") {
      const folder = body.folder || ("업무인증_" + Utilities.formatDate(new Date(), "Asia/Seoul", "yyyy-MM"));
      const fileName = body.fileName || ("photo_" + Date.now() + ".jpg");
      const url = saveBase64ImageToDrive(body.base64, fileName, folder);
      return ContentService.createTextOutput(JSON.stringify({ status: "ok", photoUrl: url }))
        .setMimeType(ContentService.MimeType.JSON);
    }

    if (action === "appendRow" && SHEET_SCHEMA[body.sheet]) {
      const sheet = ss.getSheetByName(body.sheet);
      const headers = SHEET_SCHEMA[body.sheet];
      const row = headers.map(function(h) { return body.data[h] !== undefined ? body.data[h] : ""; });
      sheet.appendRow(row);
      return ContentService.createTextOutput(JSON.stringify({ status: "ok" }))
        .setMimeType(ContentService.MimeType.JSON);
    }

    if (action === "syncTable" && SHEET_SCHEMA[body.sheet]) {
      const sheet = ss.getSheetByName(body.sheet);
      const headers = SHEET_SCHEMA[body.sheet];
      sheet.clearContents();
      sheet.appendRow(headers);
      const rows = (body.rows || []).map(function(item) {
        return headers.map(function(h) { return item[h] !== undefined ? item[h] : ""; });
      });
      if (rows.length > 0) {
        sheet.getRange(2, 1, rows.length, headers.length).setValues(rows);
      }
      return ContentService.createTextOutput(JSON.stringify({ status: "ok", count: rows.length }))
        .setMimeType(ContentService.MimeType.JSON);
    }

    return ContentService.createTextOutput(JSON.stringify({ status: "error", message: "Unknown action" }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ status: "error", message: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}
