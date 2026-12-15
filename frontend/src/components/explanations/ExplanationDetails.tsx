import { useState } from 'react';
import { Button } from '../ui/Button';
import { fetchApi, downloadFile } from '../../api/client';
import type { ExplanationForAdmin } from '../../types/api';
import { Download, Check, X } from 'lucide-react';
import styles from './ExplanationDetails.module.css';

interface Props {
  explanation: ExplanationForAdmin;
  onChecked: () => void;
}

export function ExplanationDetails({ explanation, onChecked }: Props) {
  const [isRespect, setIsRespect] = useState(explanation.status === 'ACCEPTED');
  const [loading, setLoading] = useState(false);

  const check = async (accept: boolean) => {
    setLoading(true);
    try {
      await fetchApi(`/admin/explanations/${explanation.explanatory_id}/check`, {
        method: 'PATCH',
        body: JSON.stringify({ is_respect: accept ? isRespect : false }),
      });
      onChecked();
    } catch (e: any) {
      alert(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.details}>
      <div className={styles.row}><b>Группа:</b> (определяется на бэкенде)</div>
      <div className={styles.row}><b>Дата пропуска:</b> {new Date(explanation.absence_date).toLocaleDateString('ru-RU')}</div>
      <div className={styles.row}><b>Причина:</b> {explanation.cause}</div>
      <div className={styles.row}><b>Действия:</b> {explanation.actions}</div>
      {explanation.date_write && (
        <div className={styles.row}><b>Дата написания:</b> {new Date(explanation.date_write).toLocaleString('ru-RU')}</div>
      )}
      {explanation.file_path && (
        <button
          className={styles.fileBtn}
          onClick={() => downloadFile(`/admin/explanations/${explanation.explanatory_id}/file`, `file_${explanation.explanatory_id}`)}
        >
          <Download size={16} /> Скачать файл
        </button>
      )}
      <label className={styles.checkboxRow}>
        <input type="checkbox" checked={isRespect} onChange={e => setIsRespect(e.target.checked)} />
        Уважительная причина
      </label>
      <div className={styles.actionsRow}>
        <Button onClick={() => check(true)} disabled={loading}>
          <Check size={16} /> Принять
        </Button>
        <Button variant="danger" onClick={() => check(false)} disabled={loading}>
          <X size={16} /> Отправить на переписывание
        </Button>
      </div>
    </div>
  );
}
