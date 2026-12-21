import styles from './ToggleSwitch.module.css';

interface Props {
  value: 'student' | 'head';
  onChange: (v: 'student' | 'head') => void;
}

export function ToggleSwitch({ value, onChange }: Props) {
  return (
    <div className={styles.switch}>
      <button
        type="button"
        className={`${styles.option} ${value === 'student' ? styles.active : ''}`}
        onClick={() => onChange('student')}
      >
        Студент
      </button>
      <button
        type="button"
        className={`${styles.option} ${value === 'head' ? styles.active : ''}`}
        onClick={() => onChange('head')}
      >
        Зав. отделением
      </button>
      <div className={`${styles.slider} ${value === 'head' ? styles.sliderRight : ''}`} />
    </div>
  );
}
