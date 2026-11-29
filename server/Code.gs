/**
 * 편의점 근무 런처 (v1.2.0) - 구글 드라이브 & 스프레드시트 무료 서버 (Apps Script)
 *
 * [설치 및 업데이트 방법]
 * 1. 구글 스프레드시트 상단 메뉴 [확장 프로그램] -> [Apps Script] 클릭.
 * 2. 기존 코드를 지우고 이 파일의 전체 코드를 붙여넣은 뒤 저장합니다.
 * 3. 상단 [배포] -> [새 배포] (또는 [배포 관리] -> 새 버전 배포) -> 유형: [웹 앱] 선택.
 *    - 실행 주체: 나
 *    - 액세스 권한: 모든 사용자
 * 4. 발급된 [웹 앱 URL]을 앱의 [구글 드라이브 연동] 화면에 입력합니다.
 */

const SHEET_SCHEMA = {
  Users: ["id", "name", "pin", "role", "defaultShift", "active"],
  Tasks: ["id", "shift", "time", "title", "requirePhoto", "alarmEnabled", "ttsEnabled", "ttsText"],
  Manual_Alarms: ["id", "time", "title", "ttsText", "repeatMode", "enabled", "ttsEnabled"],
  Attendance: ["id", "date", "dayOfWeek", "workerName", "type", "subTarget", "clockIn", "clockOut", "rawClockIn", "rawClockOut", "hours", "note"],
  Checklist_Log: ["id", "date", "shift", "taskId", "taskTitle", "done", "doneTime", "workerName", "photoUrl", "photoPreview"],
  Cash_Logs: ["id", "createdAt", "workerName", "baseCash", "countedCash", "diff", "breakdown", "note"],
  Rules: ["id", "category", "title", "content", "order", "updatedAt"],
  Shelves: ["id", "name", "imageUrl", "products", "memo"],
  Handover: ["id", "createdAt", "author", "type", "content", "confirmedBy"]
};

const ROOT_FOLDER_NAME = "편의점관리_사진";

function initSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  Object.keys(SHEET_SCHEMA).forEach(function(sheetName) {
    const expected = SHEET_SCHEMA[sheetName];
    let sheet = ss.getSheetByName(sheetName);
    if (!sheet) {
      sheet = ss.insertSheet(sheetName);
      sheet.appendRow(expected);
      sheet.setFrozenRows(1);
    } else if (sheet.getLastRow() >= 1) {
      const lastCol = Math.max(1, sheet.getLastColumn());
      const currentHeaders = sheet.getRange(1, 1, 1, lastCol).getValues()[0];
      expected.forEach(function(colName) {
        if (currentHeaders.indexOf(colName) === -1) {
          currentHeaders.push(colName);
          sheet.getRange(1, currentHeaders.length).setValue(colName);
        }
      });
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
  const fileId = file.getId();
  return {
    fileId: fileId,
    viewUrl: "https://drive.google.com/uc?export=view&id=" + fileId,
    thumbUrl: "https://drive.google.com/thumbnail?id=" + fileId + "&sz=w480"
  };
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
      if (h !== "photoPreview") {
        obj[h] = row[idx];
      }
    });
    return obj;
  });
}

function extractDriveFileId(url) {
  if (!url) return "";
  const m1 = String(url).match(/[?&]id=([a-zA-Z0-9_-]+)/);
  if (m1) return m1[1];
  const m2 = String(url).match(/\/d\/([a-zA-Z0-9_-]+)/);
  if (m2) return m2[1];
  return "";
}

function buildRowForSheet(sheetName, headers, item) {
  return headers.map(function(h) {
    if (sheetName === "Checklist_Log" && h === "photoPreview") {
      const fid = extractDriveFileId(item.photoUrl);
      return fid ? '=IMAGE("https://drive.google.com/thumbnail?id=' + fid + '&sz=w320")' : "";
    }
    return item[h] !== undefined ? item[h] : "";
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
      Manual_Alarms: readSheetAsObjects(ss, "Manual_Alarms"),
      Attendance: readSheetAsObjects(ss, "Attendance"),
      Checklist_Log: readSheetAsObjects(ss, "Checklist_Log"),
      Cash_Logs: readSheetAsObjects(ss, "Cash_Logs"),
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
      const saved = saveBase64ImageToDrive(body.base64, fileName, folder);
      return ContentService.createTextOutput(JSON.stringify({
        status: "ok",
        fileId: saved.fileId,
        photoUrl: saved.viewUrl,
        thumbUrl: saved.thumbUrl
      })).setMimeType(ContentService.MimeType.JSON);
    }

    if (action === "appendRow" && SHEET_SCHEMA[body.sheet]) {
      const sheet = ss.getSheetByName(body.sheet);
      const headers = SHEET_SCHEMA[body.sheet];
      const row = buildRowForSheet(body.sheet, headers, body.data || {});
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
        return buildRowForSheet(body.sheet, headers, item);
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
