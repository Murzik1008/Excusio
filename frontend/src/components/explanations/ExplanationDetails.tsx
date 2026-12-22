import { useState } from 'react';
import { Button } from '../ui/Button';
import { fetchApi, downloadFile } from '../../api/client';
import type { ExplanationForAdmin } from '../../types/api';
import { Download, Check, X } from 'lucide-react';
import styles from './ExplanationDetails.module.css';

interface Props {
  explanations: ExplanationForAdmin[];
  groupName: string;
  onChecked: () => void;
}

export function ExplanationDetails({ explanations, groupName, onChecked }: Props) {
  const [isRespect, setIsRespect] = useState(false);
  const [loading, setLoading] = useState(false);

  const first = explanations[0];

  // Дедупликация файлов по file_path (один файл — одна кнопка)
  const filesMap = new Map<string, ExplanationForAdmin>();
  explanations.forEach(exp => {
    if (exp.file_path && !filesMap.has(exp.file_path)) {
      filesMap.set(exp.file_path, exp);
    }
  });
  const files = Array.from(filesMap.values());

  const checkGroup = async (accept: boolean) => {
    setLoading(true);
    try {
      for (const exp of explanations) {
        await fetchApi(`/admin/explanations/${exp.explanatory_id}/check`, {
          method: 'PATCH',
          body: JSON.stringify({ is_respect: accept ? isRespect : false }),
        });
      }
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : 'Ошибка проверки');
    } finally {
      setLoading(false);
      onChecked();
    }
  };

  return (
    <div className={styles.details}>
      <div className={styles.row}><b>Группа:</b> {groupName}</div>
      <div className={styles.row}>
        <b>Дата пропуска:</b> {new Date(first.absence_date).toLocaleDateString('ru-RU')}
      </div>

      <div className={styles.row}>
        <b>Дисциплины:</b>
        <ul>
          {explanations.map(exp => (
            <li key={exp.explanatory_id}>{exp.discipline_name}</li>
          ))}
        </ul>
      </div>

      <div className={styles.row}><b>Причина:</b> {first.cause}</div>
      <div className={styles.row}><b>Действия:</b> {first.actions}</div>

      {first.date_write && (
        <div className={styles.row}>
          <b>Дата написания:</b> {new Date(first.date_write).toLocaleString('ru-RU')}
        </div>
      )}

      {files.length > 0 && (
        <div className={styles.row}>
          <b>Прикреплённый файл:</b>
          <ul className={styles.filesList}>
            {files.map(exp => (
              <li key={exp.explanatory_id}>
                <button
                  className={styles.fileBtn}
                  onClick={() =>
                    downloadFile(
                      `/admin/explanations/${exp.explanatory_id}/file`,
                      `file_${exp.explanatory_id}`
                    )
                  }
                >
                  <Download size={14} /> Скачать
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      <label className={styles.checkboxRow}>
        <input type="checkbox" checked={isRespect} onChange={e => setIsRespect(e.target.checked)} />
        Уважительная причина
      </label>

      <div className={styles.actionsRow}>
        <Button onClick={() => checkGroup(true)} disabled={loading}>
          <Check size={16} /> Принять
        </Button>
        <Button variant="danger" onClick={() => checkGroup(false)} disabled={loading}>
          <X size={16} /> Отправить на переписывание
        </Button>
      </div>
    </div>
  );
}
